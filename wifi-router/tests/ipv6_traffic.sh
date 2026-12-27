#!/bin/sh
# Checks the firewall with real IPv6 traffic between network namespaces: a Wi-Fi
# client, the host, and the LAN or internet. Needs root, and IPv6 in the kernel.
set -eu
cd "$(dirname "$0")/.."
cleanup() { for n in v6client v6host v6up; do ip netns del $n 2>/dev/null || true; done; }
trap cleanup EXIT
cleanup
for n in v6client v6host v6up; do ip netns add $n; ip -n $n link set lo up; done
ip link add wlan0 netns v6host type veth peer name eth0 netns v6client
ip link add end0 netns v6host type veth peer name eth0 netns v6up
ip netns exec v6host sysctl -qw net.ipv6.conf.all.forwarding=1
ip -n v6host addr add fd01::1/64 dev wlan0 nodad
ip -n v6host addr add fd02::1/64 dev end0 nodad
ip -n v6client addr add fd01::2/64 dev eth0 nodad
ip -n v6up addr add fd02::2/64 dev eth0 nodad
for link in wlan0 end0; do ip -n v6host link set $link up; done
for n in v6client v6up; do ip -n $n link set eth0 up; done
ip -n v6client route add default via fd01::1
ip -n v6up route add default via fd02::1
sleep 2

expect() {  # what, namespace, address, reachable or blocked
    if ip netns exec "$2" ping -6 -c 2 -W 1 "$3" >/dev/null 2>&1
    then result=reachable; else result=blocked; fi
    echo "$1: $result"
    [ "$result" = "$4" ] || { echo "expected: $4"; exit 1; }
}
firewall() {
    ip netns exec v6host python3 -B -c "
import sys; sys.path[:0] = ['source', 'tests']
import firewall, test_router
fw = firewall.Firewall('iptables-nft')
$1"
}

expect "Without rules, client to upstream" v6client fd02::2 reachable
expect "Without rules, upstream to client" v6up fd01::2 reachable
firewall "for _ in range(2): fw.apply(test_router.cfg(client_internet=True), 'end0', {})"
expect "With rules, client to upstream" v6client fd02::2 blocked
expect "With rules, upstream to client" v6up fd01::2 blocked
expect "With rules, client to host" v6client fd01::1 reachable
firewall "fw.remove()"
expect "Rules removed, client to upstream" v6client fd02::2 reachable
