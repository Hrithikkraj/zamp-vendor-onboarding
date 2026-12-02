from ..rules.completeness import run as run_completeness
from ..rules.format_check import run as run_format_check
from ..rules.registry_lookup import run as run_registry_lookup
from ..rules.cross_check import run as run_cross_check
from ..rules.risk_screen import run as run_risk_screen


def completeness(state, ctx):
    result = run_completeness(state.submission, ctx)
    state.all_findings.extend(result.findings)
    return result


def format_check(state, ctx):
    result = run_format_check(state.submission, ctx)
    state.all_findings.extend(result.findings)
    return result


def registry_lookup(state, ctx):
    result = run_registry_lookup(state.submission, ctx)
    state.all_findings.extend(result.findings)
    return result


def cross_check(state, ctx):
    result = run_cross_check(state.submission, ctx)
    state.all_findings.extend(result.findings)
    return result


def risk_screen(state, ctx):
    result = run_risk_screen(state.submission, ctx)
    state.all_findings.extend(result.findings)
    return result
