from __future__ import annotations

from subprocess import CompletedProcess

from netinfo.network import (
    get_bandwidth,
    get_gateway,
    get_ip_address,
    get_public_ip,
    parse_bandwidth_output,
    parse_gateway_output,
    ping_test,
)


def result(stdout: str) -> CompletedProcess[str]:
    return CompletedProcess([], 0, stdout=stdout, stderr="")


def test_parse_gateway_output() -> None:
    output = "Default Gateway . . . . . . . . . : 192.168.1.1\n"
    assert parse_gateway_output(output) == "192.168.1.1"
    assert parse_gateway_output("no gateway") == "Not Found"


def test_get_gateway_uses_ipconfig() -> None:
    calls = []

    def runner(args, **kwargs):
        calls.append((args, kwargs))
        return result("Default Gateway . . . : 10.0.0.1")

    assert get_gateway(runner) == "10.0.0.1"
    assert calls == [(["ipconfig"], {"timeout": 10})]


def test_parse_and_get_bandwidth() -> None:
    csv = '"Name","LinkSpeed"\n"Ethernet","1 Gbps"\n'
    assert parse_bandwidth_output(csv) == "Ethernet,1 Gbps"
    assert parse_bandwidth_output("") == "Unknown"

    def runner(args, **kwargs):
        assert args[:3] == ["powershell", "-NoProfile", "-Command"]
        assert kwargs == {"timeout": 10}
        return result(csv)

    assert get_bandwidth(runner) == "Ethernet,1 Gbps"


def test_ping_keeps_original_windows_arguments() -> None:
    def runner(args, **kwargs):
        assert args == ["ping", "-n", "4", "8.8.8.8"]
        assert kwargs == {"timeout": 15}
        return result("Reply from 8.8.8.8")

    assert ping_test(command_runner=runner) == "Reply from 8.8.8.8"


def test_ip_and_public_ip_dependencies_are_injectable() -> None:
    assert get_ip_address(lambda: "host", lambda name: f"{name}:10.1.2.3") == (
        "host:10.1.2.3"
    )

    class Response:
        text = "203.0.113.4"

    def http_get(url, **kwargs):
        assert url == "https://api.ipify.org"
        assert kwargs == {"timeout": 5}
        return Response()

    assert get_public_ip(http_get) == "203.0.113.4"


def test_collectors_return_errors_instead_of_crashing() -> None:
    def fail(*args, **kwargs):
        raise OSError("missing")

    assert get_ip_address(fail, fail) == "Error: missing"
    assert get_gateway(fail) == "Error: missing"
    assert get_public_ip(fail) == "Error: missing"
    assert ping_test(command_runner=fail) == "Error: missing"
    assert get_bandwidth(fail) == "Error: missing"
