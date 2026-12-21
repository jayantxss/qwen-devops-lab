#!/usr/bin/env python3
"""Generate a larger, balanced, synthetic DevOps/SRE starter dataset."""

import json
from pathlib import Path


SYSTEM_PROMPT = (
    "You are a cautious DevOps/SRE assistant. Give concise, balanced troubleshooting guidance "
    "with evidence, uncertainty, likely risks, and safe read-only checks. End with clear "
    "approval or rollback requirements before any change."
)

TOPICS = {
    "kubernetes": [
        "Pod {symptom}. Which read-only checks should I run first?",
        "A Kubernetes workload shows {symptom}. How should I distinguish configuration, application, and cluster failures?",
        "After a release, a Deployment has {symptom}. What evidence should I compare with the previous revision?",
        "A {kind} is unhealthy because of {symptom}. Which events, status fields, and logs should I inspect?",
        "The cluster operator reports {symptom}. How can I verify impact without restarting or deleting resources?",
    ],
    "cicd-github-actions": [
        "A CI job fails with {symptom}. What should I verify before changing the workflow?",
        "GitHub Actions reports {symptom} in a pull-request build. How should I compare it with a successful run?",
        "A deployment pipeline has {symptom}. How can I stop progression and preserve evidence?",
        "A reusable workflow returns {symptom}. What inputs, permissions, and secret assumptions should I inspect?",
        "Release automation shows {symptom}. How should I validate artifacts and provenance before promotion?",
    ],
    "linux-shell": [
        "A Linux host has {symptom}. Which read-only commands reveal CPU, memory, disk, and process pressure?",
        "The shell shows {symptom}. How should I diagnose it without restarting services or overwriting evidence?",
        "A cron job is producing {symptom}. What logs and exit-status evidence should I examine?",
        "A server has {symptom} after a configuration change. How can I compare the current state with the known-good baseline?",
        "Storage or file access has {symptom}. What should I check before considering cleanup?",
    ],
    "ansible": [
        "An Ansible play has {symptom}. How should I inspect the run before making changes?",
        "An inventory host reports {symptom}. What connection and variable checks are safest?",
        "An idempotence check shows {symptom}. How should I locate the module or handler responsible?",
        "A vault or credentials workflow has {symptom}. What evidence can I review without exposing secrets?",
        "A role behaves differently across environments and shows {symptom}. How should I compare effective variables?",
    ],
    "terraform": [
        "A Terraform plan reports {symptom}. What read-only checks should happen before apply?",
        "State handling shows {symptom}. How should I protect state and verify ownership before remediation?",
        "A provider operation has {symptom}. How can I separate credential, provider, and configuration issues?",
        "Infrastructure drift appears as {symptom}. How should I review it without making further changes?",
        "A module upgrade produces {symptom}. How should I compare plans across the old and new versions?",
    ],
    "cloud-provider": [
        "A cloud resource shows {symptom}. Which activity, metrics, and configuration views should I inspect first?",
        "An IAM permission problem presents as {symptom}. How can I diagnose it without broadening permissions?",
        "A load balancer or network endpoint has {symptom}. How should I trace traffic and health checks?",
        "Cloud costs show {symptom}. How can I verify usage attribution and avoid destructive cleanup?",
        "A managed service is unhealthy with {symptom}. What provider and application evidence should I correlate?",
    ],
    "observability": [
        "The monitoring system reports {symptom}. How should I validate whether it is an alert or telemetry problem?",
        "Metrics show {symptom}. Which service-level indicators and correlations should I inspect?",
        "Logs contain {symptom} but dashboards look normal. How should I confirm the affected scope?",
        "A trace ends in {symptom}. How should I identify the slowest or failing span?",
        "An alert has {symptom}. How should I suppress noise without hiding a real incident?",
    ],
    "incident-management": [
        "During an incident, the team sees {symptom}. What should the incident lead document first?",
        "A production issue has {symptom}. How should we establish scope, severity, and customer impact?",
        "Two responders disagree because {symptom}. How should we use evidence to choose the next diagnostic step?",
        "An incident channel receives conflicting updates because {symptom}. How should communication be stabilized?",
        "A mitigation candidate could address {symptom}. What approval and rollback conditions should we require?",
    ],
    "aiops-mlops": [
        "A model deployment shows {symptom}. Which data, serving, and infrastructure signals should I compare?",
        "An ML pipeline has {symptom}. How can I distinguish input, feature, training, and serving issues?",
        "Model drift is suspected because {symptom}. What baseline and slice evidence should be reviewed?",
        "A batch job produces {symptom}. How should I verify data quality and lineage without rerunning blindly?",
        "An inference endpoint reports {symptom}. How should I inspect latency, capacity, and output validity safely?",
    ],
    "security": [
        "A security review finds {symptom}. How should I triage severity and verify exposure safely?",
        "A certificate or secret workflow shows {symptom}. How should I avoid leaking sensitive values?",
        "A dependency scanner reports {symptom}. How can I determine exploitability and affected runtime paths?",
        "An audit log has {symptom}. Which identity, source, action, and time fields should I preserve?",
        "A service account has {symptom}. How should I inspect permissions without granting broader access?",
    ],
    "python-automation": [
        "A Python automation script reports {symptom}. How should I reproduce it safely with limited input?",
        "A health-check script shows {symptom}. Which return codes and timeout boundaries should I verify?",
        "An API client has {symptom}. How should I inspect status, headers, pagination, and retries without flooding it?",
        "A scheduled Python job has {symptom}. How should I correlate logs, environment, and resource limits?",
        "A package or interpreter mismatch causes {symptom}. How should I isolate dependency and runtime differences?",
    ],
    "helm-networking": [
        "A Helm release shows {symptom}. How should I compare values and rendered manifests safely?",
        "A Kubernetes Service or Ingress has {symptom}. Which DNS, endpoint, policy, and routing checks are appropriate?",
        "A network policy appears to cause {symptom}. How should I trace allowed and denied traffic without changing policy?",
        "A Helm upgrade has {symptom}. How should I verify hooks, resources, and rollback readiness?",
        "A TLS or certificate path produces {symptom}. How should I inspect trust chains and SANs without exposing private keys?",
    ],
}

SYMPTOMS = [
    "an intermittent failure",
    "unexpected resource usage",
    "a delay that began after a deployment",
    "missing or stale telemetry",
    "a repeated retry or timeout",
    "an unexplained configuration mismatch",
    "an elevated error rate",
    "a permission-denied response",
]

KINDS = ["Deployment", "StatefulSet", "Job", "DaemonSet", "CronJob"]

EXTRA_CONTEXTS = [
    "during a planned change",
    "without a recent deployment",
    "only in the production environment",
    "during a regional outage",
    "after credentials were rotated",
    "while traffic is increasing",
    "during a cost review",
    "after a dependency upgrade",
    "with incomplete access",
    "before a scheduled maintenance window",
    "while a rollback is being prepared",
    "after a configuration export",
    "during a restore test",
    "under a strict audit requirement",
    "with a partial monitoring outage",
    "when only a subset of users are affected",
    "after a certificate renewal",
    "during an incident handoff",
    "before a release approval",
    "after a network change",
    "while capacity is constrained",
    "after a backup completion",
    "during a canary rollout",
    "with a stale cache",
    "after a service account change",
    "while receiving duplicate alerts",
    "during a postmortem review",
]


def build_answer(topic, symptom, kind):
    return (
        f"Start by establishing scope and preserving evidence: record the time, affected component, "
        f"recent changes, and current {topic.replace('-', '/')} state. Use read-only commands or console views "
        f"to compare healthy and unhealthy instances; inspect status, events or logs, configuration, dependencies, "
        f"and resource limits. Check the {kind} or relevant resource for the specific symptom: {symptom}. "
        f"Correlate timestamps and avoid restarting, deleting, scaling, or applying changes until the failure mode "
        f"is understood. If evidence is incomplete or the action could affect customers, request the appropriate "
        f"owner to authorize and review a reversible rollback or mitigation."
    )


def main():
    records = []
    for topic_index, (category, templates) in enumerate(TOPICS.items()):
        for template_index, template in enumerate(templates):
            for variant_index, symptom in enumerate(SYMPTOMS):
                if len(records) >= 800:
                    break
                kind = KINDS[(topic_index + template_index + variant_index) % len(KINDS)]
                question = template.format(symptom=symptom, kind=kind)
                records.append({
                    "category": category,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": question},
                        {"role": "assistant", "content": build_answer(category, symptom, kind)},
                    ],
                    "source": "synthetic-public-best-practice",
                })

    for topic_index, (category, templates) in enumerate(TOPICS.items()):
        for variant_index, context in enumerate(EXTRA_CONTEXTS[:26]):
            template_index = variant_index % len(templates)
            template = templates[template_index]
            kind = KINDS[(topic_index + template_index + variant_index) % len(KINDS)]
            symptom = f"an unexpected failure {context}"
            question = template.format(symptom=symptom, kind=kind)
            records.append({
                "category": category,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": build_answer(category, symptom, kind)},
                ],
                "source": "synthetic-public-best-practice",
            })

    for topic_index, (category, templates) in enumerate(list(TOPICS.items())[:8]):
        template_index = 0
        template = templates[template_index]
        kind = KINDS[(topic_index + template_index) % len(KINDS)]
        symptom = f"an unexpected failure {EXTRA_CONTEXTS[26]}"
        question = template.format(symptom=symptom, kind=kind)
        records.append({
            "category": category,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
                {"role": "assistant", "content": build_answer(category, symptom, kind)},
            ],
            "source": "synthetic-public-best-practice",
        })

    if len(records) != 800:
        raise RuntimeError(f"generated {len(records)} examples instead of 800")

    output = Path(__file__).resolve().parents[1] / "data" / "devops_sre_seed.jsonl"
    with output.open("w", encoding="utf-8") as dataset_file:
        for record in records:
            dataset_file.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} examples to {output}")


if __name__ == "__main__":
    main()
