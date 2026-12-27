"""Shared static decision rule and a standard-library adapter for host-collected evidence."""
import json
import re
import sys


def classify(checks):
    """Consume (category, status, required) triples for one device's retained stages."""
    result = None
    for category, status, required in checks:
        if status == 'unmet':
            if category == 'hardware':
                return 'hardware_insufficient'
            result = 'software_missing'
        elif status == 'unknown' and required is not False:
            if result != 'software_missing':
                result = 'unknown'
        elif result is None:
            result = 'supported'
    return result or 'unknown'


def _text(record, key):
    value = record[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(key)
    return value


def assess(data):
    """Verify evidence structure, not truth. One selected path and device per invocation."""
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    scope = {k: _text(data, k) for k in ('repository_url','commit','goal','entrypoint','device_id')}
    if not re.fullmatch('[a-f0-9]{40}', scope['commit']):
        raise ValueError('commit')
    stages = data['stages']
    if not isinstance(stages, list) or not stages:
        raise ValueError('stages')
    results = {}
    combined = []
    for stage in stages:
        key = _text(stage, 'stage_id')
        if key in results or not isinstance(stage['checks'], list):
            raise ValueError('duplicate stage or invalid checks')
        evidence = []
        checks = []
        covered = False
        for c in stage['checks']:
            kind, status = c['category'], c['status']
            if kind not in ('hardware','software','artifact','coverage') or status not in ('met','unmet','unknown'):
                raise ValueError('category or status')
            if c.get('device_id', scope['device_id']) != scope['device_id'] or c.get('commit', scope['commit']) != scope['commit']:
                raise ValueError('check scope mismatch')
            _text(c, 'field')
            _text(c, 'detail')
            required = c.get('required', True)
            if required is not True and required is not False and required is not None:
                raise ValueError('required')
            if status == 'unmet' and required is not True:
                raise ValueError('only confirmed requirements can block')
            if status != 'unknown':
                _text(c, 'path')
                if type(c['line']) is not int or c['line'] < 1:
                    raise ValueError('line')
                if kind != 'coverage':
                    _text(c, 'device_evidence')
            if kind == 'coverage' and c['field'] == 'stage_requirements' and status == 'met' and required is True:
                covered = True
            evidence.append({k: c[k] for k in ('category', 'field', 'status', 'detail',
                                               'path', 'line', 'device_evidence') if k in c}
                            | {'required': required})
            checks.append((kind, status, required))
        missing = not covered or not any(k != 'coverage' and req is True for k, _, req in checks)
        if missing:
            checks.append(('coverage','unknown',True))
        results[key] = dict(outcome=classify(checks), incomplete_coverage=missing, checks=evidence)
        combined.extend(checks)
    return dict(**scope, stages=results, outcome=classify(combined), startup_validation='not_run',
                artifact_load_validation='not_run', target_validation='not_run')


if __name__ == '__main__':
    try:
        print(json.dumps(assess(json.load(sys.stdin)), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError) as exc:
        sys.exit(f'Invalid evidence: {exc}')
