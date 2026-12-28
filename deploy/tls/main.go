// Omega's external TLS listeners. A route can only reach its configured backend.
package main

import (
	"bufio"
	"crypto/tls"
	"encoding/binary"
	"encoding/json"
	"errors"
	"flag"
	"io"
	"log"
	"net"
	"net/http"
	"net/http/httputil"
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

type route struct {
	Name     string `json:"name"`
	Protocol string `json:"protocol"`
	Port     int    `json:"port"`
	Backend  string `json:"backend"`
}

type bufferedConn struct {
	net.Conn
	r *bufio.Reader
}

func (c bufferedConn) Read(p []byte) (int, error) { return c.r.Read(p) }

// libpq can request GSS encryption before SSLRequest. Decline GSS, require TLS,
// and preserve the first handshake byte for clients using direct negotiation.
func postgresTLS(conn net.Conn) (net.Conn, error) {
	r := bufio.NewReader(conn)
	for i := 0; i < 2; i++ {
		first, err := r.Peek(1)
		if err != nil {
			return nil, err
		}
		if first[0] == 0x16 {
			return bufferedConn{conn, r}, nil
		}
		var packet [8]byte
		if _, err := io.ReadFull(r, packet[:]); err != nil {
			return nil, err
		}
		if binary.BigEndian.Uint32(packet[:4]) != 8 {
			break
		}
		code := binary.BigEndian.Uint32(packet[4:])
		if code == 80877103 {
			_, err := conn.Write([]byte{'S'})
			return bufferedConn{conn, r}, err
		}
		if code != 80877104 || i != 0 {
			break
		}
		if _, err := conn.Write([]byte{'N'}); err != nil {
			return nil, err
		}
	}
	return nil, errors.New("PostgreSQL requires SSL negotiation")
}

func forward(raw net.Conn, config *tls.Config, dest route) {
	defer raw.Close()
	raw.SetDeadline(time.Now().Add(12 * time.Second))
	if dest.Protocol == "postgres" {
		var err error
		raw, err = postgresTLS(raw)
		if err != nil {
			return
		}
	}
	client := tls.Server(raw, config)
	if client.Handshake() != nil {
		return
	}
	defer client.Close()
	backend, err := net.DialTimeout("tcp", dest.Backend, 5*time.Second)
	if err != nil {
		return
	}
	defer backend.Close()
	client.SetDeadline(time.Time{})
	done := make(chan struct{}, 2)
	go func() {
		io.Copy(backend, client)
		backend.(*net.TCPConn).CloseWrite()
		done <- struct{}{}
	}()
	go func() {
		io.Copy(client, backend)
		client.CloseWrite()
		done <- struct{}{}
	}()
	<-done
	select {
	case <-done:
	case <-time.After(30 * time.Second):
	}
}

func webProxy(host string, dest route) http.Handler {
	port := strconv.Itoa(dest.Port)
	authority := net.JoinHostPort(host, port)
	backend := &url.URL{Scheme: "http", Host: dest.Backend}
	proxy := &httputil.ReverseProxy{
		Rewrite: func(p *httputil.ProxyRequest) {
			p.SetURL(backend)
			p.Out.Host = authority
			p.SetXForwarded()
			p.Out.Header.Set("X-Forwarded-Port", port)
			p.Out.Header.Set("X-Forwarded-Proto", "https")
			for _, h := range []string{"X-Forwarded-User", "X-Forwarded-Email", "X-Forwarded-Groups", "X-Forwarded-Prefix", "Remote-User", "X-Real-IP"} {
				p.Out.Header.Del(h)
			}
			// Ports on one DNS name share a cookie namespace. The issuer has a separate proxy.
			p.Out.Header.Del("Cookie")
			for _, c := range p.In.Cookies() {
				if !identityCookie(c.Name) {
					p.Out.AddCookie(c)
				}
			}
		},
		ModifyResponse: func(r *http.Response) error {
			if loc, err := r.Location(); err == nil && loc.Scheme == "http" && loc.Host == authority {
				loc.Scheme = "https"
				r.Header.Set("Location", loc.String())
			}
			cookies := r.Header.Values("Set-Cookie")
			r.Header.Del("Set-Cookie")
			for _, raw := range cookies {
				cookie, err := http.ParseSetCookie(raw)
				if err == nil && !identityCookie(cookie.Name) {
					if !cookie.Secure {
						raw += "; Secure"
					}
					r.Header.Add("Set-Cookie", raw)
				}
			}
			return nil
		},
		ErrorHandler: func(w http.ResponseWriter, _ *http.Request, _ error) {
			http.Error(w, "Service unavailable", http.StatusBadGateway)
		},
	}
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !strings.EqualFold(r.Host, authority) || r.Method == http.MethodConnect {
			w.WriteHeader(http.StatusMisdirectedRequest)
			return
		}
		proxy.ServeHTTP(w, r)
	})
}

func identityCookie(name string) bool {
	for _, prefix := range []string{"KEYCLOAK_", "AUTH_SESSION_ID", "KC_", "__Host-KC_", "__Secure-KC_"} {
		if strings.HasPrefix(name, prefix) {
			return true
		}
	}
	return false
}

func serve(host string, cert tls.Certificate, dest route) {
	listener, err := net.Listen("tcp", ":"+strconv.Itoa(dest.Port))
	if err != nil {
		log.Fatal(err)
	}
	cfg := &tls.Config{MinVersion: tls.VersionTLS12, Certificates: []tls.Certificate{cert}}
	switch dest.Protocol {
	case "https":
		srv := &http.Server{Handler: webProxy(host, dest), ReadHeaderTimeout: 15 * time.Second,
			IdleTimeout: 90 * time.Second, TLSConfig: cfg, ErrorLog: log.New(io.Discard, "", 0)}
		log.Fatal(srv.ServeTLS(listener, "", ""))
	case "postgres":
		cfg.NextProtos = []string{"postgresql"}
	case "grpc":
		cfg.NextProtos = []string{"h2"}
	}
	slots := make(chan struct{}, 512)
	for {
		conn, err := listener.Accept()
		if err != nil {
			log.Fatal(err)
		}
		select {
		case slots <- struct{}{}:
			go func() {
				defer func() { <-slots }()
				forward(conn, cfg, dest)
			}()
		default:
			conn.Close()
		}
	}
}

func main() {
	check := flag.Bool("check", false, "validate the mounted certificate, key, host and listener catalog")
	flag.Parse()
	host := os.Getenv("TLS_HOST")
	cert, err := tls.LoadX509KeyPair("/run/tls/tls.crt", "/run/tls/tls.key")
	if err != nil {
		log.Fatal(err)
	}
	if cert.Leaf == nil || host == "" || cert.Leaf.VerifyHostname(host) != nil ||
		time.Now().Before(cert.Leaf.NotBefore) || !time.Now().Before(cert.Leaf.NotAfter) {
		log.Fatal("certificate must be current and cover TLS_HOST")
	}
	var routes []route
	if err := json.Unmarshal([]byte(os.Getenv("TLS_ROUTES")), &routes); err != nil || len(routes) == 0 {
		log.Fatal("expected TLS_ROUTES JSON array")
	}
	ports := make(map[int]bool)
	for _, r := range routes {
		if _, _, err := net.SplitHostPort(r.Backend); err != nil || r.Port < 1024 || r.Port > 65535 || ports[r.Port] {
			log.Fatal("invalid backend or port for ", r.Name)
		}
		ports[r.Port] = true
		switch r.Protocol {
		case "https", "postgres", "grpc", "kafka", "bolt", "redis":
		default:
			log.Fatal("unknown TLS protocol for ", r.Name)
		}
	}
	log.Printf("TLS for %s covers %d ports through %s", host, len(routes), cert.Leaf.NotAfter.UTC())
	if !*check {
		for _, r := range routes {
			go serve(host, cert, r)
		}
		select {}
	}
}
