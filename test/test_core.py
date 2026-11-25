from textwrap import dedent

import pytest

from puppetboard.core import get_friendly_error, get_error_html


@pytest.mark.parametrize("raw_message,friendly_message", [
    ("Could not retrieve catalog from remote server: Error 500 on SERVER: Server Error: Evaluation "
     "Error: Error while evaluating a Resource Statement, Evaluation Error: Error while evaluating "
     "a Function Call, This envs has Consul ACLs enabled. Please add the app 'statsproxy' to the "
     "'profiles::consul::server::policies' hiera key. (file: "
     "/etc/puppetlabs/code/environments/patch/modules/consul_wrapper/functions/service"
     "/get_acl_token.pp, line: 22, column: 7) (file: "
     "/etc/puppetlabs/code/environments/patch/modules/roles/manifests/tomcat/stats.pp, line: 39) "
     "on node foo.bar.com", """
     Error while evaluating a Resource Statement:

      Error while evaluating a Function Call:

      This envs has Consul ACLs enabled. Please add the app 'statsproxy' to the 'profiles::consul::server::policies' hiera key. (file: …/consul_wrapper/functions/service/get_acl_token.pp, line: 22, column: 7)

     …in …/roles/manifests/tomcat/stats.pp, line: 39.
     """),

    ("Could not retrieve catalog from remote server: Error 500 on SERVER: Server Error: "
     "Evaluation Error: Error while evaluating a Method call, Could not find class "
     "::profiles::snapshot_restore for foo.bar.com (file: "
     "/etc/puppetlabs/code/environments/qa/manifests/site.pp, line: 31, column: 7) on node "
     "foo.bar.com", """
     Error while evaluating a Method call:

      Could not find class ::profiles::snapshot_restore

     …in …/qa/manifests/site.pp, line: 31, column: 7.
     """),
])
def test_get_friendly_error(raw_message, friendly_message):
    raw_message = dedent(raw_message)
    friendly_message = dedent(friendly_message).strip()
    assert get_friendly_error("Puppet", raw_message, "foo.bar.com") == friendly_message


@pytest.mark.parametrize("show_error_as", ['friendly', 'raw'])
def test_get_error_html_escapes(show_error_as):
    html = get_error_html("foo.bar.com", "<img src=x onerror=alert(1)>",
                          "<script>alert(1)</script>\nsecond line", show_error_as)
    assert '<script>' not in html
    assert '<img' not in html
    assert '&lt;script&gt;alert(1)&lt;/script&gt;' in html


@pytest.mark.parametrize("certname", [
    "foo(",
    "(a*)*b",
])
def test_get_friendly_error_certname_is_not_a_regex(certname):
    raw_message = f"Could not find class ::foo for {certname} in site.pp on node {certname}"
    assert get_friendly_error("Puppet", raw_message, certname) == \
        "Could not find class ::foo in site.pp"

    raw_message = "Failed on node " + "a" * 40 + "!"
    assert get_friendly_error("Puppet", raw_message, certname) == raw_message
