"""Tests for bot_helpers.py — constants, pure helpers, and API functions."""

import json
import re
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

import bot_helpers


# ── Pure / stateless functions ──────────────────────────────────────────────

def test_today():
    """today() returns a string matching YYYY-MM-DD."""
    result = bot_helpers.today()
    assert re.match(r'^\d{4}-\d{2}-\d{2}$', result), \
        f"Expected YYYY-MM-DD, got {result!r}"


def test_now():
    """now() returns a string matching YYYY-MM-DD HH:MM."""
    result = bot_helpers.now()
    assert re.match(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$', result), \
        f"Expected YYYY-MM-DD HH:MM, got {result!r}"


def test_md_escape_plain_text():
    """Regular text passes through unchanged."""
    assert bot_helpers.md_escape("hello world") == "hello world"
    assert bot_helpers.md_escape("") == ""
    assert bot_helpers.md_escape("abc 123") == "abc 123"


def test_md_escape_special_chars():
    """Each Markdown special character gets escaped with a backslash."""
    specials = ['*', '_', '[', ']', '(', ')', '~', '`', '>', '#',
                '+', '-', '|', '{', '}', '.', '!', '=']
    for ch in specials:
        result = bot_helpers.md_escape(ch)
        assert result == '\\' + ch, \
            f"md_escape({ch!r}) expected {('\\\\' + ch)!r}, got {result!r}"


def test_md_escape_mixed_text():
    """Mixed text with special chars interspersed."""
    result = bot_helpers.md_escape("hello *world* [link]")
    assert '\\*' in result
    assert '\\[' in result
    assert '\\]' in result
    # non-special characters stay put
    assert 'hello' in result
    assert 'world' in result
    assert 'link' in result


def test_md_escape_none():
    """None input becomes empty string (str(None or '') == 'None' actually)."""
    result = bot_helpers.md_escape(None)
    # str(None or '') → str('') → '' — wait, no:
    # str(None or '') → str('') → ''    because `None or ''` evaluates to `''`
    assert result == ''


# ── Constants ───────────────────────────────────────────────────────────────

def test_role_constants():
    """Role constants have the expected numeric values."""
    assert bot_helpers.ROLE_OWNER == 4
    assert bot_helpers.ROLE_EXEC == 3
    assert bot_helpers.ROLE_FOREMAN == 2
    assert bot_helpers.ROLE_SUB == 1
    assert bot_helpers.ROLE_NONE == 0


def test_role_names():
    """ROLE_NAMES dict has all 5 keys with correct emoji labels."""
    assert len(bot_helpers.ROLE_NAMES) == 5
    assert bot_helpers.ROLE_NAMES[4] == '\U0001f451 Owner'   # 👑
    assert bot_helpers.ROLE_NAMES[3] == '\u2b50 Exec'        # ⭐
    assert bot_helpers.ROLE_NAMES[2] == '\U0001f527 Foreman' # 🔧
    assert bot_helpers.ROLE_NAMES[1] == '\U0001f477 Sub'     # 👷
    assert bot_helpers.ROLE_NAMES[0] == '\u274c No Access'   # ❌


def test_factory_url():
    """FACTORY is a string defaulting to http://localhost:3100."""
    assert isinstance(bot_helpers.FACTORY, str)
    assert bot_helpers.FACTORY == 'http://localhost:3100'


# ── api_get ─────────────────────────────────────────────────────────────────

def test_api_get_success():
    """api_get returns parsed JSON from the response body."""
    mock_body = MagicMock()
    mock_body.read.return_value = json.dumps({'items': []}).encode()

    with patch('urllib.request.urlopen', return_value=mock_body):
        result = bot_helpers.api_get('/api/test')
        assert result == {'items': []}


def test_api_get_failure():
    """api_get returns {} when urlopen raises URLError."""
    with patch('urllib.request.urlopen',
               side_effect=urllib.error.URLError('connection refused')):
        result = bot_helpers.api_get('/api/test')
        assert result == {}


# ── api_post ────────────────────────────────────────────────────────────────

def test_api_post_success():
    """api_post returns parsed JSON on success."""
    mock_body = MagicMock()
    mock_body.read.return_value = json.dumps({'ok': True}).encode()

    with patch('urllib.request.urlopen', return_value=mock_body):
        result = bot_helpers.api_post('/api/test', {'key': 'val'})
        assert result == {'ok': True}


def test_api_post_failure():
    """api_post returns {'error': str(exception)} on URLError."""
    with patch('urllib.request.urlopen',
               side_effect=urllib.error.URLError('timeout')):
        result = bot_helpers.api_post('/api/test', {'key': 'val'})
        assert 'error' in result
        assert 'timeout' in result['error']


# ── ops_* (mock the internal api_get / api_post) ────────────────────────────

def test_ops_get(monkeypatch):
    """ops_get calls api_get with correct path and returns .get('items')."""
    mock_data = {'items': [{'id': 1, 'name': 'test'}]}

    def _fake_get(path):
        return mock_data

    monkeypatch.setattr(bot_helpers, 'api_get', _fake_get)
    result = bot_helpers.ops_get('tasks')
    assert result == [{'id': 1, 'name': 'test'}]


def test_ops_get_with_project(monkeypatch):
    """ops_get appends &project= when project is provided."""
    captured = []

    def _fake_get(path):
        captured.append(path)
        return {'items': []}

    monkeypatch.setattr(bot_helpers, 'api_get', _fake_get)
    bot_helpers.ops_get('tasks', project='demo-site')
    path = captured[0]
    assert 'collection=tasks' in path
    assert 'project=demo-site' in path


def test_ops_add(monkeypatch):
    """ops_add calls api_post with correct path and body."""
    captured_path = None
    captured_data = None

    def _fake_post(path, data):
        nonlocal captured_path, captured_data
        captured_path = path
        captured_data = data
        return {'result': 'ok'}

    monkeypatch.setattr(bot_helpers, 'api_post', _fake_post)
    result = bot_helpers.ops_add('tasks', {'name': 'New Task'})
    assert captured_path == '/api/ops'
    assert captured_data == {'collection': 'tasks', 'item': {'name': 'New Task'}}
    assert result == {'result': 'ok'}


def test_ops_update(monkeypatch):
    """ops_update calls api_post with id and updates in body."""
    captured_data = None

    def _fake_post(path, data):
        nonlocal captured_data
        captured_data = data
        return {'result': 'updated'}

    monkeypatch.setattr(bot_helpers, 'api_post', _fake_post)
    result = bot_helpers.ops_update('tasks', '42', {'status': 'done'})
    assert captured_data == {
        'collection': 'tasks',
        'id': '42',
        'updates': {'status': 'done'},
    }
    assert result == {'result': 'updated'}


def test_ops_delete(monkeypatch):
    """ops_delete calls api_post with action:'delete' in body."""
    captured_data = None

    def _fake_post(path, data):
        nonlocal captured_data
        captured_data = data
        return {'result': 'deleted'}

    monkeypatch.setattr(bot_helpers, 'api_post', _fake_post)
    result = bot_helpers.ops_delete('tasks', '99')
    assert captured_data == {
        'collection': 'tasks',
        'id': '99',
        'action': 'delete',
    }
    assert result == {'result': 'deleted'}