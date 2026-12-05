"""Audit the Mansur handoff without inventing exposure times from discovery dates."""
import csv
from datetime import datetime, timedelta
from .weather import ROOT, save_json


def audit(rows):
    output = []
    for row in rows:
        stamp = row.get('report_time_local')
        status = 'time_unverified'
        reason = 'No explicit timestamp. Verify night assignment against the source before scoring.'
        if stamp:
            report = datetime.fromisoformat(stamp)
            evening = datetime.fromisoformat(row['night_start']).replace(hour=20)
            if evening <= report <= evening + timedelta(hours=12):
                status = 'timestamp_candidate'
                reason = 'Reported timestamp is in 20:00–08:00; source, appliance and coordinates still need review.'
            else:
                status = 'outside_window'
                reason = 'Reported timestamp lies outside the model window 20:00–08:00.'
        output.append(dict(id=row['id'], status=status, reason=reason, source=row['source']))
    return dict(total=len(rows), timestamp_candidates=sum(r['status']=='timestamp_candidate' for r in output),
                time_unverified=sum(r['status']=='time_unverified' for r in output),
                outside_window=sum(r['status']=='outside_window' for r in output), rows=output,
                interpretation='Timestamp screening only. These are not additional independently validated nights. Existing pilot cases overlap this table.')


def main():
    with (ROOT / 'data/incidents.csv').open(encoding='utf-8-sig', newline='') as stream:
        result = audit(list(csv.DictReader(stream)))
    save_json(ROOT / 'model/mansur_audit.json', result)
    print({key: result[key] for key in ('total','timestamp_candidates','time_unverified','outside_window')})


if __name__ == '__main__':
    main()
