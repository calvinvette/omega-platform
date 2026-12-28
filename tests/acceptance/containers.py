"""Build and exercise a disposable Stack slice. No developer .env or shared names."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import secrets
import subprocess
import sys

from gateway import Gateway, eventually

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from releases import verify  # noqa: E402


def run(engine):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled for acceptance tests')
    release = verify.load()
    digest = verify.audit(release)
    prefix = 'omega-check-' + secrets.token_hex(6)
    state = prefix + '-state'
    tokens = {key: secrets.token_urlsafe(32) for key in ('operator', 'viewer', 'runtime')}
    password = secrets.token_urlsafe(32)
    images = {'kafka': 'docker.io/apache/kafka:4.4.0'}

    def cli(*args, env=None, check=True):
        return subprocess.run([engine, *args], cwd=ROOT / 'omega-stack', capture_output=True,
                              text=True, check=check, env=env, timeout=180)

    def launch(name, config, *args):
        # Pass only the named fixture variables. Never put a token in argv or copy a host env file.
        flags = [part for key in config for part in ('-e', key)]
        cli('run', '-d', '--name', prefix + '-' + name, '--network', prefix, '--network-alias', name,
            *flags, *args, images[name], env={**os.environ, **config})

    def remove(name):
        cli('rm', '-f', '-v', prefix + '-' + name, check=False)

    def gateway():
        launch('web', {
            'HOSTUI_STACK_TOKEN': tokens['operator'], 'HOSTUI_VIEWER_TOKEN': tokens['viewer'],
            'HOSTUI_RUNTIME_TOKEN': tokens['runtime'], 'HOSTUI_STACK_DIGEST': digest,
            'KAFKA_BOOTSTRAP_SERVERS': 'kafka:29092', 'PIPELINE_HEALTH_URL': 'http://pipeline:8000/health',
        }, '-v', state + ':/var/lib/omega-hostui', '-p', '127.0.0.1::3000')
        address = cli('port', prefix + '-web', '3000/tcp').stdout.strip()
        assert address.startswith('127.0.0.1:')
        return int(address.split(':')[1])

    def replace():
        cli('stop', prefix + '-web')
        remove('web')
        return gateway()

    with ExitStack() as cleanup:
        for service in ('postgres', 'pipeline', 'web'):
            image = f'localhost/{prefix}-{service}:test'
            context = ['--build-context', 'hostui=../omega-hostui'] if service == 'web' else []
            subprocess.run([engine, 'build', *context, '-t', image, '-f',
                            f'deploy/{service.title()}.Containerfile', '.'], cwd=ROOT / 'omega-stack', check=True)
            images[service] = image
            cleanup.callback(cli, 'image', 'rm', image, check=False)
        cli('network', 'create', prefix)
        cleanup.callback(cli, 'network', 'rm', prefix, check=False)
        cli('volume', 'create', state)
        cleanup.callback(cli, 'volume', 'rm', state, check=False)
        for name in ('postgres', 'kafka', 'pipeline', 'web'):
            cleanup.callback(remove, name)
        launch('postgres', {'POSTGRES_PASSWORD': password})
        launch('kafka', {
            'KAFKA_PROCESS_ROLES': 'broker,controller', 'KAFKA_NODE_ID': '1',
            'KAFKA_CONTROLLER_QUORUM_VOTERS': '1@kafka:9093', 'KAFKA_CONTROLLER_LISTENER_NAMES': 'CONTROLLER',
            'KAFKA_LISTENERS': 'INTERNAL://:29092,CONTROLLER://:9093',
            'KAFKA_ADVERTISED_LISTENERS': 'INTERNAL://kafka:29092', 'KAFKA_INTER_BROKER_LISTENER_NAME': 'INTERNAL',
            'KAFKA_LISTENER_SECURITY_PROTOCOL_MAP': 'INTERNAL:PLAINTEXT,CONTROLLER:PLAINTEXT',
            'KAFKA_AUTO_CREATE_TOPICS_ENABLE': 'false', 'KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR': '1',
            'KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS': '0',
        })
        eventually('Postgres', lambda: cli('exec', prefix + '-postgres', 'pg_isready', '-h', '127.0.0.1',
                                           '-U', 'postgres', check=False).returncode == 0)
        for topic in ('omega.lifecycle.v1', 'omega.notifications.v1'):
            cli('exec', prefix + '-kafka', '/opt/kafka/bin/kafka-topics.sh', '--bootstrap-server', 'kafka:29092',
                '--create', '--if-not-exists', '--topic', topic, '--partitions', '1', '--replication-factor', '1')
        launch('pipeline', {
            'PGHOST': 'postgres', 'PGUSER': 'postgres', 'PGDATABASE': 'postgres', 'PGPASSWORD': password,
            'HOSTUI_RUNTIME_TOKEN': tokens['runtime'], 'HOSTUI_RENEW_SECONDS': '2',
        })
        Gateway(gateway(), tokens, release['packages'][0]).exercise(replace)
        # Consume one real lifecycle record independently of the browser and the SQLite outbox.
        cli('exec', prefix + '-web', 'python3', '-c', '''
from kafka import KafkaConsumer
import json
consumer = KafkaConsumer('omega.lifecycle.v1', bootstrap_servers='kafka:29092', group_id=None,
                         enable_auto_commit=False, auto_offset_reset='earliest', consumer_timeout_ms=15000)
with_event = json.loads(next(consumer).value)
assert with_event['eventId'] and with_event['sequence'] >= 1
consumer.close()
''')
        print('Kafka lifecycle consumption passed', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=['docker', 'podman'], default='docker')
    run(parser.parse_args().engine)
