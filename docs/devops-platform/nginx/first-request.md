# 1 · Install Nginx and serve the first request

## What is running?

The master process reads configuration and manages workers. A worker handles many connections through an event loop. When a backend waits, the worker can attend to other sockets. Waiting requests still consume memory, connections and file descriptors. A proxied request commonly needs both a client socket and an upstream socket.

A reload asks the master to apply a new configuration and start a new generation of workers. Old workers finish existing work. A restart stops and starts the service. For routine configuration edits, test and reload, then verify with a **new connection**.

## Install on Ubuntu

Use a fresh, isolated Ubuntu 22.04 or 24.04 VM. Run curl inside the VM, including when the host is a Mac. Package installation can start a default site on port 80. Keep the VM off public networks. On a dedicated lab VM stop the default service after inspecting it. Do not stop a shared service.

```bash
sudo apt update
sudo apt install -y nginx curl python3 openssl
nginx -v
nginx -V 2>&1 | head -4
sudo nginx -t
systemctl status nginx --no-pager
sudo ss -ltnp | grep nginx
```

If the package service is active, request `curl -I http://127.0.0.1/` and then run `sudo systemctl stop nginx` on that dedicated VM. This stops the package instance until its next start. The lab uses its own process and configuration.

## Create an isolated prefix

Use one **Bash** session throughout. Start as a regular user. The following directory contains configuration, keys, process IDs and logs. Keep the path printed by `pwd`. Check the output of `ss` before starting. If any listed port is occupied, use a clean VM.

```bash
umask 077
export LAB="$(mktemp -d "$HOME/nginx-lab.XXXXXX")"
cd "$LAB"
pwd
mkdir html logs
ss -ltn | grep -E ':(8080|8081|8082|8085|8443) ' || echo "Lab ports free"
printf 'edge ready\n' > html/index.html
touch pool.conf gateway.conf tls.conf
cat > lab.sh <<'SH'
ng() { nginx -p "$LAB/" -c nginx.conf "$@"; }
apply_lab() { ng -t && ng -s reload && sleep 1; }
SH
source lab.sh
```

If you reconnect, set `LAB` to that exact path, then run `cd "$LAB" && source lab.sh`. Check which processes survived before resuming. Plain `sudo nginx -t` tests the package configuration, so use `ng -t` from here onward.

## Read the configuration from the outside in

`http` contains shared HTTP settings. `server` owns the listener. `location = /` matches only the root path. `try_files` checks the local file and returns 404 when it is missing. Empty includes reserve space for later lessons.

```bash
cat > nginx.conf <<'NG'
worker_processes 1;
pid logs/nginx.pid;
error_log logs/error.log notice;
events { worker_connections 512; }
http {
    client_body_temp_path body;
    proxy_temp_path proxy;
    fastcgi_temp_path fastcgi;
    uwsgi_temp_path uwsgi;
    scgi_temp_path scgi;
    log_format trace '$request_id "$request" status=$status total=$request_time '
                     'peer="$upstream_addr" result="$upstream_status" '
                     'connect="$upstream_connect_time" header="$upstream_header_time" '
                     'response="$upstream_response_time"';
    access_log logs/access.log trace;
    include pool.conf;
    server {
        listen 127.0.0.1:8080;
        server_name localhost;
        root html;
        location = / { try_files /index.html =404; }
        location / { return 404; }
        include routes.conf;
    }
    include gateway.conf;
    include tls.conf;
}
NG
touch routes.conf
ng -t && ng
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/missing
tail -2 logs/access.log
ps -o pid,ppid,args -p "$(cat logs/nginx.pid)" --ppid "$(cat logs/nginx.pid)"
```

Expect **200** with `edge ready` and **404** for the missing path. Both log entries should show `peer="-"`. Neither contacted a backend. One worker makes later scheduling experiments easier to interpret.

Some packages print an early warning about the default error log when run unprivileged. Check the test result and the local error log. If startup fails, inspect the path in the error before proceeding. Never run this lab as root to mask a permissions issue.

## Break configuration without breaking service

```bash
printf 'invalid_lab_directive on;\n' > routes.conf
ng -t
curl -sS http://127.0.0.1:8080/
: > routes.conf
apply_lab
ng -T 2>&1 | grep -E 'configuration file|listen '
```

The test should report an unknown directive. The running process still serves the last accepted configuration. The file on disk and live behavior can disagree. `ng -T` parses the files on disk and expands includes. Avoid sharing its complete output because configuration can contain sensitive values.

**Checkpoint.** Explain why `curl /missing` cannot diagnose a backend outage in this configuration. To stop here, use [cleanup](operations.md#cleanup).

[Next · Add two backends →](balance.md)
