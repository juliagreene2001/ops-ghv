#!/usr/bin/env python3
"""Preview the local lab's 24-hour Phoenix policy; mutate only with a reviewed plan."""

import argparse
import base64
import hashlib
import http.client
import json
from urllib.parse import urlsplit

DEFAULT_ID = base64.b64encode(b"ProjectTraceRetentionPolicy:0").decode()
FIELDS = """id name cronExpression rule {
  __typename
  ... on TraceRetentionRuleMaxDays { maxDays }
  ... on TraceRetentionRuleMaxCount { maxCount }
  ... on TraceRetentionRuleMaxDaysOrCount { maxDays maxCount }
}"""
QUERY = """query LabRetentionPreview {
  defaultProjectTraceRetentionPolicy { %s }
  projects(first: 100) {
    edges { node { id name traceRetentionPolicy { id } } }
    pageInfo { hasNextPage }
  }
}""" % FIELDS
MUTATION = """mutation LabRetentionApply($input: PatchProjectTraceRetentionPolicyInput!) {
  patchProjectTraceRetentionPolicy(input: $input) { node { %s } }
}""" % FIELDS


def endpoint_parts(endpoint):
    parsed = urlsplit(endpoint)
    if (parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "::1"}
            or parsed.username or parsed.password or parsed.path not in {"", "/"}
            or parsed.query or parsed.fragment):
        raise ValueError("Endpoint must be an explicit HTTP loopback host and port, without a path")
    if parsed.port is None:
        raise ValueError("An explicit lab port is required")
    return parsed.hostname, parsed.port


def graphql(endpoint, query, variables=None):
    host, port = endpoint_parts(endpoint)
    conn = http.client.HTTPConnection(host, port, timeout=15)
    try:
        conn.request("POST", "/graphql", json.dumps({"query": query, "variables": variables or {}}),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:  # Never follow a redirect to another service.
            raise ValueError(f"Phoenix returned HTTP {response.status}")
        result = json.loads(response.read())
        if result.get("errors") or not isinstance(result.get("data"), dict):
            raise ValueError("Phoenix rejected the policy request; no success is claimed")
        return result["data"]
    finally:
        conn.close()


def preview(data, endpoint):
    endpoint_parts(endpoint)
    policy = data["defaultProjectTraceRetentionPolicy"]
    projects = data["projects"]
    nodes = sorted((edge["node"] for edge in projects["edges"]), key=lambda p: p["id"])
    if policy["id"] != DEFAULT_ID or policy["name"] != "Default":
        raise ValueError("Unexpected default policy; inspect it manually")
    if projects["pageInfo"]["hasNextPage"]:
        raise ValueError("Project list is incomplete; refusing a global policy change")
    if len(nodes) != 1 or nodes[0]["name"] != "default":
        raise ValueError("This helper is scoped to the lab's single 'default' project")
    if nodes[0]["traceRetentionPolicy"]["id"] != DEFAULT_ID:
        raise ValueError("The lab project has a custom policy; refusing to replace it")
    proposed = {"id": DEFAULT_ID, "cronExpression": "0 * * * *",
                "rule": {"maxDays": {"maxDays": 1}}}
    plan = {"endpoint": endpoint, "current_policy": policy, "projects": nodes,
            "proposed_input": proposed}
    plan_id = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    return {"mode": "preview", "plan_id": plan_id, **plan,
            "effect": "Traces starting more than 24h ago become eligible at hourly UTC sweeps. "
                      "Scheduling/outage lag and physical database remnants remain possible."}


def run(endpoint, apply=False, plan_id=None, request=graphql):
    plan = preview(request(endpoint, QUERY), endpoint)
    if not apply:
        return plan
    if not plan_id or plan_id != plan["plan_id"]:
        raise ValueError("Apply requires the unchanged plan_id from a reviewed preview")
    request(endpoint, MUTATION, {"input": plan["proposed_input"]})
    verified = preview(request(endpoint, QUERY), endpoint)
    current = verified["current_policy"]
    if (current["cronExpression"] != "0 * * * *"
            or current["rule"] != {"__typename": "TraceRetentionRuleMaxDays", "maxDays": 1}):
        raise ValueError("Policy write was not verified; inspect Phoenix before continuing")
    return {"mode": "applied", "policy": current,
            "note": "Verified configuration only, not a completed sweep or physical erasure."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default="http://127.0.0.1:6007")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--plan-id")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(run(args.endpoint, args.apply, args.plan_id), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")


if __name__ == "__main__":
    main()
