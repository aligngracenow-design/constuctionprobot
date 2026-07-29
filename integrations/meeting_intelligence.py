#!/usr/bin/env python3
"""
Meeting Intelligence — Google Meet Transcript → Action Items
Stdlib-only. Uses OpenRouter LLM to extract structured data from transcripts.

Flow:
  1. Watch Google Calendar for meetings with Meet links
  2. After meeting ends, pull transcript via Google Meet API
  3. LLM extracts: summary, action items, decisions, key people
  4. Feeds into ProBot event bus and Company Brain

For now: text-based input (paste transcript). Google Meet API integration
requires Workspace OAuth — Phase 2.

Usage:
  from meeting_intelligence import MeetingIntel
  mi = MeetingIntel()
  result = mi.analyze_transcript(transcript_text, project="EDENS Mixed-Use")
  # Returns structured: {summary, action_items, decisions, people, risk_flags}
"""

import json
import os
import re
import time
import urllib.request
import urllib.error

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════
DIR = os.path.dirname(os.path.abspath(__file__))
AGENTFORCE_DIR = os.path.dirname(DIR)
MEETING_CACHE = os.path.join(
    os.environ.get('MURVIS_DATA_DIR', os.path.join(AGENTFORCE_DIR, 'data')),
    'meeting_intel.json'
)


# Reuse OR_KEY from factory_server if available, else env
def _get_or_key():
    """Get OpenRouter key from env (same key factory_server.py uses)."""
    key = os.environ.get('OR_KEY', '')
    if key:
        return key
    # Fallback: try to read from factory_server.py
    try:
        factory_path = os.path.join(AGENTFORCE_DIR, 'factory_server.py')
        with open(factory_path) as f:
            content = f.read()
        m = re.search(r"OR_KEY\s*=\s*_p\('([^']+)',\s*'([^']+)'\)", content)
        if m:
            return m.group(1) + m.group(2)
    except Exception:
        pass
    return ''


OR_KEY = _get_or_key()

MEETING_ANALYSIS_PROMPT = """You are a construction project meeting analyst. Read the following meeting transcript and extract structured data.

Return ONLY valid JSON — no explanation, no markdown, no code fences. The JSON object must have these keys:

{
  "summary": "2-3 sentence summary of the meeting in plain English",
  "action_items": [
    {"task": "what needs to be done", "who": "person responsible", "deadline": "due date or null", "priority": "high/medium/low"}
  ],
  "decisions": [
    {"decision": "what was decided", "impact": "budget/schedule impact if any", "approved_by": "who approved it"}
  ],
  "people_mentioned": ["list of names mentioned"],
  "risk_flags": [
    {"flag": "description of risk", "severity": "high/medium/low"}
  ],
  "next_meeting": "date/time if mentioned, or null"
}

Transcript:
{transcript}"""


class MeetingIntel:
    """Google Meet transcript analysis engine."""

    def __init__(self, or_key=None):
        self.or_key = or_key or OR_KEY

    def health(self):
        """Check if the meeting intelligence engine is ready."""
        return {
            'connected': bool(self.or_key),
            'model': 'OpenRouter (meeting analysis)',
            'ready': bool(self.or_key),
        }

    def analyze_transcript(self, transcript, project='Unknown', meeting_date=None):
        """
        Analyze a meeting transcript and extract structured data.

        Args:
            transcript: Raw meeting transcript text
            project: Project name for context
            meeting_date: ISO date string (defaults to today)

        Returns:
            dict with summary, action_items, decisions, people_mentioned, risk_flags
        """
        if not self.or_key:
            return self._offline_analysis(transcript, project)

        if not transcript or len(transcript.strip()) < 20:
            return {'error': 'Transcript too short (min 20 chars)', 'project': project}

        date = meeting_date or time.strftime('%Y-%m-%d')
        prompt = MEETING_ANALYSIS_PROMPT.replace('{transcript}', transcript[:8000])

        try:
            result = self._call_llm(prompt)
            # Parse LLM response as JSON
            data = json.loads(result) if isinstance(result, str) else result
            # Enrich with metadata
            data['project'] = project
            data['meeting_date'] = date
            data['analyzed_at'] = time.strftime('%Y-%m-%d %H:%M')
            data['transcript_length'] = len(transcript)
            # Cache result
            self._cache_result(date, project, data)
            return data
        except (json.JSONDecodeError, MeetingIntelError):
            result = ''  # ensure result is bound for the regex fallback below
            # LLM returned non-JSON — try to extract JSON block
            m = re.search(r'\{[\s\S]*\}', result if isinstance(result, str) else str(result))
            if m:
                try:
                    data = json.loads(m.group())
                    data['project'] = project
                    data['meeting_date'] = date
                    return data
                except json.JSONDecodeError:
                    pass
            # Fall back to offline
            return self._offline_analysis(transcript, project)

    def _call_llm(self, prompt):
        """Call OpenRouter LLM for transcript analysis."""
        body = json.dumps({
            'model': 'google/gemini-flash-1.5-8b:free',
            'messages': [
                {'role': 'system', 'content': 'You are a construction meeting analyst. Return ONLY valid JSON. No markdown, no explanation.'},
                {'role': 'user', 'content': prompt},
            ],
            'temperature': 0.3,
            'max_tokens': 2000,
        }).encode()

        req = urllib.request.Request(
            'https://openrouter.ai/api/v1/chat/completions',
            data=body,
            headers={
                'Authorization': f'Bearer {self.or_key}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://probot.works',
                'X-Title': 'ProBot Meeting Intelligence',
            }
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                resp = json.loads(r.read())
                return resp['choices'][0]['message']['content']
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise MeetingIntelError(f"LLM call failed: {err_body[:300]}") from e

    def _offline_analysis(self, transcript, project):
        """
        Regex-based fallback when OR_KEY is not configured.
        Extracts action items (lines with 'will', 'needs to', 'action'),
        decisions (lines with 'decided', 'approved', 'agreed'),
        and people (capitalized names).
        """
        lines = [l.strip() for l in transcript.split('\n') if l.strip()]

        action_pattern = re.compile(
            r'(?:action|todo|will|needs?\s+to|should|must|has\s+to)\s+(.+)',
            re.IGNORECASE
        )
        decision_pattern = re.compile(
            r'(?:decided|approved|agreed|confirmed|resolved)\s+(?:that|to|on)?\s*(.+)',
            re.IGNORECASE
        )
        risk_pattern = re.compile(
            r'(?:risk|concern|issue|problem|delay|blocker).{0,30}?(.+)',
            re.IGNORECASE
        )
        name_pattern = re.compile(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b')

        action_items = []
        decisions = []
        risk_flags = []
        people = set()

        for line in lines:
            am = action_pattern.search(line)
            if am:
                action_items.append({
                    'task': am.group(1).strip()[:200],
                    'who': '',
                    'deadline': None,
                    'priority': 'medium',
                })

            dm = decision_pattern.search(line)
            if dm:
                decisions.append({
                    'decision': dm.group(1).strip()[:200],
                    'impact': '',
                    'approved_by': '',
                })

            rm = risk_pattern.search(line)
            if rm:
                risk_flags.append({
                    'flag': rm.group(1).strip()[:200],
                    'severity': 'medium',
                })

            for nm in name_pattern.finditer(line):
                name = nm.group(1)
                # Skip common false positives
                if name.lower() not in ('the', 'this', 'that', 'with', 'from', 'will', 'what', 'when', 'where', 'which', 'there', 'their', 'they', 'have', 'been', 'were', 'about', 'would', 'could', 'should', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'january', 'february', 'march', 'april', 'june', 'july', 'august', 'september', 'october', 'november', 'december'):
                    if len(name) > 2:
                        people.add(name)

        date = time.strftime('%Y-%m-%d')
        result = {
            'summary': f'Meeting analysis for {project} (offline mode — regex extraction). Found {len(action_items)} potential action items and {len(decisions)} decisions.',
            'action_items': action_items[:20],
            'decisions': decisions[:10],
            'people_mentioned': sorted(people)[:30],
            'risk_flags': risk_flags[:10],
            'next_meeting': None,
            'project': project,
            'meeting_date': date,
            'analyzed_at': time.strftime('%Y-%m-%d %H:%M'),
            'transcript_length': len(transcript),
            'mode': 'offline',
        }
        self._cache_result(date, project, result)
        return result

    # ─── Action Item Extraction (for direct use by ProBot) ─────

    def extract_action_items(self, transcript, project='Unknown'):
        """Convenience: return just action items from a transcript."""
        result = self.analyze_transcript(transcript, project)
        return result.get('action_items', [])

    # ─── Cache ─────────────────────────────────────────────────

    def _cache_result(self, date, project, data):
        """Store meeting analysis for later retrieval."""
        os.makedirs(os.path.dirname(MEETING_CACHE), exist_ok=True)
        try:
            cache = {}
            if os.path.exists(MEETING_CACHE):
                with open(MEETING_CACHE) as f:
                    cache = json.load(f)
            key = f"{date}_{project}"
            cache[key] = data
            # Keep last 100 meetings
            if len(cache) > 100:
                oldest = sorted(cache.keys())[:len(cache) - 100]
                for k in oldest:
                    del cache[k]
            with open(MEETING_CACHE, 'w') as f:
                json.dump(cache, f, indent=2)
        except OSError:
            pass

    def list_cached_meetings(self, project=None):
        """List previously analyzed meetings."""
        if not os.path.exists(MEETING_CACHE):
            return []
        with open(MEETING_CACHE) as f:
            cache = json.load(f)
        items = []
        for key, data in cache.items():
            if project and data.get('project') != project:
                continue
            items.append({
                'key': key,
                'project': data.get('project'),
                'date': data.get('meeting_date'),
                'summary': data.get('summary', '')[:150],
                'action_count': len(data.get('action_items', [])),
                'decision_count': len(data.get('decisions', [])),
            })
        return sorted(items, key=lambda x: x.get('date', ''), reverse=True)


class MeetingIntelError(Exception):
    """Meeting intelligence error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    mi = MeetingIntel()

    if len(sys.argv) < 2:
        # Test with sample transcript
        sample = """
        Graham: Okay let's talk about the Peterson project. We need the windows ordered by Friday.
        Paul: I'll handle that. Also, the plumbing rough-in failed inspection — we need to call the plumber back.
        Graham: Approved. What about the roof? Are we on track?
        Paul: Roofers start Monday. But we're still waiting on the truss engineering — that's our bottleneck.
        Graham: That's a risk. Let's flag it. I decided we're going with the Andersen 400 series windows, not the Pella.
        Paul: Noted. Budget impact?
        Graham: About $4,200 more but worth it for the warranty. Ryan will update the budget in Procore.
        Paul: Next meeting Thursday at 2pm?
        Graham: Yes. Let's do it at the site trailer.
        """
        result = mi.analyze_transcript(sample, project='Peterson Restaurant')
        print(json.dumps(result, indent=2))
    else:
        cmd = sys.argv[1]
        if cmd == 'health':
            print(json.dumps(mi.health(), indent=2))
        elif cmd == 'list':
            items = mi.list_cached_meetings()
            print(json.dumps(items, indent=2))
        elif cmd == 'analyze' and len(sys.argv) > 2:
            with open(sys.argv[2]) as f:
                transcript = f.read()
            result = mi.analyze_transcript(transcript, project=sys.argv[3] if len(sys.argv) > 3 else 'Unknown')
            print(json.dumps(result, indent=2))
        else:
            print("Usage: python3 meeting_intelligence.py [health|list|analyze FILE PROJECT]")
            print("  (no args runs sample transcript analysis)")