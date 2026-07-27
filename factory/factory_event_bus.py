"""Event Bus mixin for FactoryHandler — ProBot OS Event Bus."""
import json, secrets, time
from urllib.parse import urlparse, parse_qs


class EventBusMixin:
    """Mixin providing event bus API endpoints for the factory server."""

    # ── allowed values ──────────────────────────────────────────
    _VALID_TYPES = {'task', 'risk', 'decision', 'rfi', 'issue', 'photo', 'note'}
    _VALID_SOURCES = {'voice', 'photo', 'telegram', 'meeting', 'manual'}
    _VALID_PRIORITIES = {'high', 'medium', 'low'}

    @staticmethod
    def _validate_event(event):
        """Validate an event dict. Returns list of error strings (empty = valid)."""
        errors = []

        if not isinstance(event, dict):
            return ['event must be a dict']

        # required fields
        for field in ('project', 'type', 'source', 'title'):
            if not event.get(field):
                errors.append(f'missing required field: {field}')

        # type
        if event.get('type') and event['type'] not in EventBusMixin._VALID_TYPES:
            errors.append(f"invalid type '{event['type']}'; must be one of {sorted(EventBusMixin._VALID_TYPES)}")

        # source
        if event.get('source') and event['source'] not in EventBusMixin._VALID_SOURCES:
            errors.append(f"invalid source '{event['source']}'; must be one of {sorted(EventBusMixin._VALID_SOURCES)}")

        # priority (optional, defaults to medium)
        if event.get('priority') and event['priority'] not in EventBusMixin._VALID_PRIORITIES:
            errors.append(f"invalid priority '{event['priority']}'; must be one of {sorted(EventBusMixin._VALID_PRIORITIES)}")

        return errors

    def handle_event_post(self):
        """POST /api/events — create a new event."""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return

            payload = json.loads(self.rfile.read(length))

            # Validate
            errors = self._validate_event(payload)
            if errors:
                self.send_json({'ok': False, 'errors': errors}, 400)
                return

            # Auto-gen id, timestamp, default priority
            event = dict(payload)  # shallow copy
            event['id'] = 'evt-' + secrets.token_hex(6)
            event['created_at'] = event.get('created_at', time.strftime('%Y-%m-%d %H:%M'))
            if 'priority' not in event:
                event['priority'] = 'medium'

            # Save to ops 'events' collection
            ops = self._ops_load()
            if 'events' not in ops:
                ops['events'] = []
            ops['events'].append(event)
            self._ops_save(ops)

            self.send_json({'ok': True, 'id': event['id']})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_event_get(self):
        """GET /api/events?project=X&type=Y — list events with optional filters."""
        try:
            qs = parse_qs(urlparse(self.path).query)
            ops = self._ops_load()
            events = ops.get('events', [])

            project = qs.get('project', [None])[0]
            if project:
                events = [e for e in events if e.get('project', '').lower() == project.lower()]

            evt_type = qs.get('type', [None])[0]
            if evt_type:
                events = [e for e in events if e.get('type', '').lower() == evt_type.lower()]

            self.send_json({'events': events, 'count': len(events)})
        except Exception as e:
            self.send_json({'events': [], 'error': str(e)}, 500)