"""Read an existing RepoPilot report without a model, web server or repository access."""
import argparse
import json
import sys


def _priority(check):
    # Preserve the feasibility engine's verdict. Rank checks for display only.
    if check['status'] == 'unmet':
        return 0 if check['category'] == 'hardware' else 1
    if check['status'] != 'unknown' or check.get('required') is False:
        return None
    if check['category'] == 'artifact':
        return 2
    return 4 if check['category'] == 'coverage' else 3


def _next(check):
    kind, field = check['category'], check['field']
    if kind == 'artifact':
        if field == 'avoid_training':
            return '核验这台设备上可替代训练的权重及其他必需产物。'
        if check.get('observed') == 'digest_mismatch':
            return '文件摘要与清单不符。先核对文件版本、来源和目标提交，暂停复用该文件。'
        if check.get('observed') == 'missing':
            return '核对这台设备的工作目录和输入路径，确认文件是否已就绪。'
        return '核对这台设备上的输入路径、文件清单与兼容性记录。文件存在仍需单独验证加载。'
    if kind == 'coverage':
        if field != 'stage_requirements':
            return '核对目标入口、实际配置和触发该分支的参数。'
        return '对照所选入口和配置，补充该阶段的必要条件及来源。'
    if kind == 'hardware':
        return '对照文档要求，核对目标工作目录和这台设备的最新资源快照。'
    if field in {'cuda', 'mps'}:
        return f'核对目标解释器中的 {field.upper()} 可用性，并检查入口是否提供其他设备选项。'
    if kind == 'software':
        return '核对该阶段所用解释器的依赖版本和可用性，更新环境快照后复评。'
    return '核对所选入口的参数、配置和分支条件。'


def _device(device, stages, selected):
    summary = {key: device[key] for key in
               ('device_id', 'outcome', 'startup_validation', 'target_validation')}
    summary['retained_stages'] = [s['stage_id'] for s in device['stages']]
    summary['skipped_stages'] = list(device.get('skipped_stages', []))
    summary['priority'] = None
    if not selected:
        summary['next_step'] = '尚未选定目标入口。请核对任务、脚本和配置后再评估设备。'
        return summary
    if not device['stages']:
        summary['next_step'] = '没有可评估的阶段。请核对该设备的阶段计划和产物证据。'
        return summary

    best = None
    for stage in device['stages']:
        for check in stage['checks']:
            rank = _priority(check)
            if rank is None or (best is not None and rank >= best):
                continue
            best = rank
            source = check.get('evidence') or next(
                (r['evidence'] for r in check.get('requirements', []) if r.get('evidence')), None)
            key = stage['stage_id']
            summary['priority'] = dict(stage_id=key, entrypoint=stages.get(key, key),
                field=check['field'], status=check['status'], required=check.get('required'),
                detail=check['detail'], observed=check.get('observed'),
                evidence={k: source[k] for k in ('path', 'line_start', 'url')} if source else None)
            summary['next_step'] = _next(check)
    if best is None:
        summary['next_step'] = ('可安排独立的启动验证，再检查产物加载和目标结果。'
                                if device['outcome'] == 'supported' else '请查阅完整报告，核对未确认的条件。')
    return summary


def summarize_report(report):
    """Produce one bounded priority per device. Never combine evidence across devices."""
    if not isinstance(report, dict) or report.get('schema_version') != '0.5':
        raise ValueError('仅支持 RepoPilot 0.5 静态报告格式')
    stages = {s['stage_id']: s['entrypoint'] for s in report['remaining_dag']['stages']}
    targets = report['target_stages']
    return dict(repository_url=report['repository_url'], commit=report['commit'],
                target_stages=list(targets), artifact_load_validation=report['artifact_load_validation'],
                devices=[_device(d, stages, targets) for d in report['devices']])


def main():
    parser = argparse.ArgumentParser(description='离线提取 RepoPilot 每台设备的首要问题和下一步')
    parser.add_argument('report', type=argparse.FileType('r', encoding='utf-8'), nargs='?', default=sys.stdin)
    args = parser.parse_args()
    try:
        data = json.load(args.report)
        result = summarize_report(data.get('report', data))
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        parser.error(f'无法读取静态报告，检查格式和必需字段。{exc}')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
