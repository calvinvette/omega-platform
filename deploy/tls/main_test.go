package main

import (
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestPostgres(t *testing.T) {
	for _, tc := range []struct {
		name    string
		preface string
		replies string
	}{
		{"direct", "", ""},
		{"negotiated", "\x00\x00\x00\x08\x04\xd2\x16\x2f", "S"},
		{"gss", "\x00\x00\x00\x08\x04\xd2\x16\x30\x00\x00\x00\x08\x04\xd2\x16\x2f", "NS"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			server, client := net.Pipe()
			defer server.Close()
			defer client.Close()
			server.SetDeadline(time.Now().Add(time.Second))
			go func() {
				for index, response := range tc.replies {
					_, _ = io.WriteString(client, tc.preface[index*8:(index+1)*8])
					data := make([]byte, 1)
					if _, err := io.ReadFull(client, data); err != nil || data[0] != byte(response) {
						return
					}
				}
				_, _ = io.WriteString(client, "\x16\x03\x01")
			}()
			conn, err := postgresTLS(server)
			if err != nil {
				t.Fatal(err)
			}
			data := make([]byte, 3)
			if _, err := io.ReadFull(conn, data); err != nil || string(data) != "\x16\x03\x01" {
				t.Fatal("preface consumed TLS bytes")
			}
		})
	}
}

func TestRejectPlaintext(t *testing.T) {
	server, client := net.Pipe()
	defer server.Close()
	defer client.Close()
	server.SetDeadline(time.Now().Add(time.Second))
	go io.WriteString(client, "\x00\x00\x00\x08\x00\x03\x00\x00")
	if _, err := postgresTLS(server); err == nil {
		t.Fatal("accepted a plaintext StartupMessage")
	}
}

func TestForwarding(t *testing.T) {
	backend := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Host != "example.test:8180" || r.Header.Get("X-Forwarded-Proto") != "https" ||
			r.Header.Get("X-Forwarded-Port") != "8180" || r.Header.Get("X-Forwarded-Host") != r.Host ||
			r.Header.Get("X-Forwarded-User") != "" || r.Header.Get("Cookie") != "app=session" {
			t.Error("untrusted proxy metadata or identity cookie crossed the boundary")
		}
		w.Header().Set("Location", "http://example.test:8180/login")
		w.Header().Set("Set-Cookie", "app=login; HttpOnly; Path=/")
		w.WriteHeader(302)
	}))
	defer backend.Close()
	proxy := webProxy("example.test", route{Port: 8180, Backend: strings.TrimPrefix(backend.URL, "http://")})
	r := httptest.NewRequest("GET", "https://example.test:8180/", nil)
	r.Header.Set("X-Forwarded-Host", "spoof.test")
	r.Header.Set("X-Forwarded-User", "admin")
	r.Header.Set("Cookie", "KEYCLOAK_IDENTITY=private; app=session; AUTH_SESSION_ID=private")
	w := httptest.NewRecorder()
	proxy.ServeHTTP(w, r)
	if w.Code != 302 || w.Header().Get("Location") != "https://example.test:8180/login" ||
		!strings.Contains(w.Header().Get("Set-Cookie"), "Secure") {
		t.Fatal("HTTPS redirect or cookie downgrade")
	}
	r.Host = "elsewhere.example:8180"
	w = httptest.NewRecorder()
	proxy.ServeHTTP(w, r)
	if w.Code != 421 {
		t.Fatal("accepted a foreign Host header")
	}
}
