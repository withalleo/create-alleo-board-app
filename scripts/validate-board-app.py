#!/usr/bin/env python3
"""Validate an Alleo board app import file (<name>.AlleoBoardApp.txt).

Checks the meta comment blocks, the WIDGETSETTINGS footer (position, JSON,
required/forbidden keys, types), the actions, the backend proxy entries, and
cross-checks the footer against the alleo.* usage in the HTML.

Usage:
    python validate-board-app.py <file> [--previous <older file>]

Exit code 0 when no errors were found (warnings are allowed), 1 otherwise.
Python standard library only.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BOOLEAN_KEYS = [
    'iframeAllowScripts',
    'iframeAllowForms',
    'iframeAllowOrientationLock',
    'iframeAllowPointerLock',
    'iframeDisableUserActions',
    'iframeDisableScrolling',
    'iframeUnloadWhenOffScreen',
    'enableIframeCommunication',
    'enableGetParams',
    'enableGetUser',
    'enableIframeFuncAddContent',
    'enableSyncedStatus',
    'enableActionFlowState',
    'enableIframeFuncBoardObjectContent',
    'enableBackendProxy',
    'iframeAllowMicrophone',
]
ARRAY_KEYS = ['incomingActions', 'outgoingActions', 'requiredAPIfunctions']
STRING_KEYS = ['backgroundColor', 'textColor', 'primaryColor', 'font']
OTHER_REQUIRED_KEYS = ['iframeReferrerPolicy', 'enabledColorPickers', 'version', 'contentId', 'DefaultWidth', 'DefaultHeight']
OPTIONAL_KEYS = ['allowedProtectedBackends', 'allowedPublicUrls']
FORBIDDEN_KEYS = ['htmlContent', 'sourceType', 'url', 'fileId', 'overwriteTextColor', 'boardObjectWhitelist', 'newContentContainer']
REQUIRED_KEYS = BOOLEAN_KEYS + ARRAY_KEYS + STRING_KEYS + OTHER_REQUIRED_KEYS
ALLOWED_KEYS = set(REQUIRED_KEYS + OPTIONAL_KEYS)

REFERRER_POLICIES = {'no-referrer', 'origin', 'strict-origin'}
COLOR_PICKERS = ['background', 'primary', 'text', 'font']
DATA_TYPES = {'Text', 'Number', 'Boolean', 'Numbers', 'AnyArray', 'Any'}
PROXY_METHODS = {'QueryParam', 'Header'}
PROXY_CONNECTIONS = {'Http', 'WebSocket'}
ACTION_ID = re.compile(r'^[a-zA-Z0-9_-]+$')
CONTENT_ID = re.compile(r'^[A-Za-z0-9_-]{8,64}$')
VERSION = re.compile(r'^\d+\.\d{8}$')

KNOWN_API = {
    'initialize',
    'onError',
    'triggerAction',
    'onIncomingAction',
    'getParams',
    'user',
    'requestColorUpdate',
    'setSyncedStatus',
    'requestSyncedStatus',
    'onSyncedStatusUpdate',
    'defineStatusValues',
    'addContent',
    'getBoardObjectContent',
    'replaceBoardObjectContent',
    'appendBoardObjectContent',
    'fetchProtectedUrlJSON',
    'fetchProtectedUrlText',
    'fetchProtectedUrlBinary',
    'mic',
}

# alleo.* name -> footer flag that must be true when the name is used
FLAG_FOR_API = {
    'setSyncedStatus': 'enableSyncedStatus',
    'requestSyncedStatus': 'enableSyncedStatus',
    'onSyncedStatusUpdate': 'enableSyncedStatus',
    'defineStatusValues': 'enableActionFlowState',
    'addContent': 'enableIframeFuncAddContent',
    'getBoardObjectContent': 'enableIframeFuncBoardObjectContent',
    'replaceBoardObjectContent': 'enableIframeFuncBoardObjectContent',
    'appendBoardObjectContent': 'enableIframeFuncBoardObjectContent',
    'mic': 'iframeAllowMicrophone',
    'getParams': 'enableGetParams',
    'user': 'enableGetUser',
    'fetchProtectedUrlJSON': 'enableBackendProxy',
    'fetchProtectedUrlText': 'enableBackendProxy',
    'fetchProtectedUrlBinary': 'enableBackendProxy',
}

BLOCKED_APIS = {
    'localStorage': r'\blocalStorage\b',
    'sessionStorage': r'\bsessionStorage\b',
    'document.cookie': r'\bdocument\.cookie\b',
    'IndexedDB': r'\bindexedDB\b',
    'window.open()': r'\bwindow\.open\s*\(',
    'alert()/confirm()/prompt()': r'(?<![\w.])(alert|confirm|prompt)\s*\(',
    'navigator.geolocation': r'\bnavigator\.geolocation\b',
    'getUserMedia()': r'\bgetUserMedia\s*\(',
    'getDisplayMedia()': r'\bgetDisplayMedia\s*\(',
    'Notification API': r'\bNotification\.requestPermission\b|\bnew\s+Notification\s*\(',
    'navigator.clipboard': r'\bnavigator\.clipboard\b',
    'requestFullscreen()': r'\brequestFullscreen\s*\(',
    'serviceWorker': r'\bnavigator\.serviceWorker\b',
    'PaymentRequest': r'\bPaymentRequest\b',
    'navigator.bluetooth/usb': r'\bnavigator\.(bluetooth|usb)\b',
    'navigator.credentials': r'\bnavigator\.credentials\b',
    'parent/top access': r'\b(window\.)?(parent|top)\.(document|location)\b',
}

META_BLOCKS = ['WIDGETNAME', 'WIDGETDESCRIPTION', 'WIDGETHELP']
FOOTER = re.compile(r'<!--\s*WIDGETSETTINGS:\s*(.*?)\s*-->\s*\Z', re.S)


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)


def read_text(path):
    try:
        return Path(path).read_text(encoding='utf-8-sig')
    except (OSError, UnicodeDecodeError) as exc:
        sys.exit(f'Cannot read {path}: {exc}')


def parse_footer(text, report):
    matches = list(re.finditer(r'<!--\s*WIDGETSETTINGS:', text))
    if not matches:
        report.error('No <!-- WIDGETSETTINGS: {...} --> footer found.')
        return None, text
    if len(matches) > 1:
        report.error(f'Found {len(matches)} WIDGETSETTINGS footers; exactly one is allowed.')
    footer = FOOTER.search(text, matches[-1].start())
    if not footer:
        report.error('The WIDGETSETTINGS footer must be the last content in the file (only whitespace may follow its closing -->).')
        return None, text[: matches[-1].start()]
    html = text[: footer.start()]
    if not re.search(r'</html>\s*\Z', html, re.I):
        report.error('The WIDGETSETTINGS footer must come right after </html>.')
    raw = footer.group(1)
    try:
        settings = json.loads(raw)
    except json.JSONDecodeError as exc:
        report.error(f'Footer JSON is invalid: {exc}')
        return None, html
    if not isinstance(settings, dict):
        report.error('Footer JSON must be an object.')
        return None, html
    return settings, html


def check_meta_blocks(html, report):
    head = html.lstrip()
    positions = []
    for name in META_BLOCKS:
        match = re.search(r'<!--\s*' + name + r':\s*(.*?)-->', html, re.S)
        if not match:
            report.error(f'Missing <!-- {name}: ... --> comment block.')
            continue
        positions.append(match.start())
        body = match.group(1).strip()
        if '<!--' in body:
            report.error(f'{name} block must not contain "<!--".')
        if not body:
            report.error(f'{name} block is empty.')
        elif name != 'WIDGETHELP' and '\n' in body:
            report.error(f'{name} must be a single line of plain text.')
        elif name == 'WIDGETHELP' and not 500 <= len(body) <= 2000:
            report.warn(f'WIDGETHELP is {len(body)} characters; aim for 500-2000.')
    if len(positions) == len(META_BLOCKS):
        if positions != sorted(positions):
            report.error('Meta blocks must appear in the order WIDGETNAME, WIDGETDESCRIPTION, WIDGETHELP.')
        if not head.startswith('<!--'):
            report.error('The file must start with the WIDGETNAME comment block.')
        if re.search(r'<(!doctype|html)\b', html[: max(positions)], re.I):
            report.error('Meta blocks must come before <!DOCTYPE html> / <html>.')


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_member(value, allowed):
    return isinstance(value, str) and value in allowed


def check_keys(settings, report):
    for key in REQUIRED_KEYS:
        if key not in settings:
            report.error(f'Missing required footer key "{key}".')
    for key in settings:
        if key in FORBIDDEN_KEYS:
            report.error(f'Forbidden footer key "{key}".')
        elif key not in ALLOWED_KEYS:
            report.error(f'Unknown footer key "{key}" (the import silently ignores it).')

    for key in BOOLEAN_KEYS:
        if key in settings and not isinstance(settings[key], bool):
            report.error(f'"{key}" must be a boolean.')
    for key in ARRAY_KEYS:
        if key in settings and not isinstance(settings[key], list):
            report.error(f'"{key}" must be an array.')
    for key in STRING_KEYS:
        if key in settings and not isinstance(settings[key], str):
            report.error(f'"{key}" must be a string.')

    if 'iframeReferrerPolicy' in settings and not is_member(settings['iframeReferrerPolicy'], REFERRER_POLICIES):
        report.error(f'"iframeReferrerPolicy" must be one of {sorted(REFERRER_POLICIES)}.')

    pickers = settings.get('enabledColorPickers')
    if 'enabledColorPickers' in settings:
        if not isinstance(pickers, dict):
            report.error('"enabledColorPickers" must be an object.')
        else:
            for name in COLOR_PICKERS:
                if not isinstance(pickers.get(name), bool):
                    report.error(f'"enabledColorPickers.{name}" must be a boolean.')
            for name in pickers:
                if name not in COLOR_PICKERS:
                    report.error(f'Unknown key "enabledColorPickers.{name}".')

    version = settings.get('version')
    if 'version' in settings and not (isinstance(version, str) and VERSION.match(version)):
        report.error('"version" must be a string like "1.00000001" (integer, dot, 8 digits).')
    content_id = settings.get('contentId')
    if 'contentId' in settings and not (isinstance(content_id, str) and CONTENT_ID.match(content_id)):
        report.error('"contentId" must be 8-64 characters of A-Z, a-z, 0-9, "_" or "-".')

    for key in ('DefaultWidth', 'DefaultHeight'):
        if key in settings and not (is_number(settings[key]) and settings[key] > 0):
            report.error(f'"{key}" must be a positive number.')

    apis = settings.get('requiredAPIfunctions')
    if isinstance(apis, list):
        for name in apis:
            if not isinstance(name, str):
                report.error('"requiredAPIfunctions" must contain only strings.')
            elif name.startswith('alleo.'):
                report.error(f'"requiredAPIfunctions" entry "{name}" must not have the "alleo." prefix.')
            elif name not in KNOWN_API:
                report.warn(f'"requiredAPIfunctions" entry "{name}" is not a known SDK endpoint.')
        if len(set(map(str, apis))) != len(apis):
            report.error('"requiredAPIfunctions" contains duplicates.')


def check_action_data(data, where, report):
    if not isinstance(data, list):
        report.error(f'{where} must be an array of {{"id", "label", "type"}} objects.')
        return
    seen = set()
    for index, field in enumerate(data):
        item = f'{where}[{index}]'
        if not isinstance(field, dict):
            report.error(f'{item} must be an object.')
            continue
        field_id = field.get('id')
        if not (isinstance(field_id, str) and ACTION_ID.match(field_id)):
            report.error(f'{item}.id must match ^[a-zA-Z0-9_-]+$.')
        elif field_id in seen:
            report.error(f'{item}.id "{field_id}" is duplicated.')
        else:
            seen.add(field_id)
        if not (isinstance(field.get('label'), str) and field['label'].strip()):
            report.error(f'{item}.label must be a non-empty string.')
        if not is_member(field.get('type'), DATA_TYPES):
            report.error(f'{item}.type must be one of {sorted(DATA_TYPES)}.')


def check_actions(settings, report):
    for key, data_key, other_key in (('incomingActions', 'inputData', 'outputData'), ('outgoingActions', 'outputData', 'inputData')):
        actions = settings.get(key)
        if not isinstance(actions, list):
            continue
        seen = set()
        for index, action in enumerate(actions):
            where = f'{key}[{index}]'
            if not isinstance(action, dict):
                report.error(f'{where} must be an object.')
                continue
            action_id = action.get('id')
            if not (isinstance(action_id, str) and ACTION_ID.match(action_id)):
                report.error(f'{where}.id must match ^[a-zA-Z0-9_-]+$.')
            elif action_id in seen:
                report.error(f'{where}.id "{action_id}" is duplicated.')
            else:
                seen.add(action_id)
            if not (isinstance(action.get('label'), str) and action['label'].strip()):
                report.error(f'{where}.label must be a non-empty string.')
            if other_key in action:
                report.error(f'{where} must not have "{other_key}" (only {data_key} is allowed in {key}).')
            if data_key in action:
                check_action_data(action[data_key], f'{where}.{data_key}', report)

    outgoing = settings.get('outgoingActions')
    if isinstance(outgoing, list):
        loaded = [a for a in outgoing if isinstance(a, dict) and a.get('id') == 'onloaded']
        if not loaded:
            report.error('outgoingActions must include {"id": "onloaded", "label": "Loaded"}.')
        elif 'outputData' in loaded[0]:
            report.error('The "onloaded" outgoing action must not have outputData.')


def check_backends(settings, report):
    backends = settings.get('allowedProtectedBackends')
    if backends is not None:
        if not isinstance(backends, dict):
            report.error('"allowedProtectedBackends" must be an object keyed by keyId.')
            backends = {}
        for key_id, backend in backends.items():
            schemas = backend.get('backendSchemas') if isinstance(backend, dict) else None
            if not isinstance(schemas, list) or not schemas:
                report.error(f'allowedProtectedBackends["{key_id}"].backendSchemas must be a non-empty array.')
                continue
            for index, schema in enumerate(schemas):
                where = f'allowedProtectedBackends["{key_id}"].backendSchemas[{index}]'
                if not isinstance(schema, dict):
                    report.error(f'{where} must be an object.')
                    continue
                if not is_member(schema.get('method'), PROXY_METHODS):
                    report.error(f'{where}.method must be one of {sorted(PROXY_METHODS)}.')
                if not isinstance(schema.get('template'), str) or not schema['template']:
                    report.error(f'{where}.template must be a non-empty string.')
                if not is_member(schema.get('connection'), PROXY_CONNECTIONS):
                    report.error(f'{where}.connection must be one of {sorted(PROXY_CONNECTIONS)}.')
                urls = schema.get('allowedUrls')
                if not isinstance(urls, list) or not urls or not all(isinstance(u, str) and u for u in urls):
                    report.error(f'{where}.allowedUrls must be a non-empty array of URLs.')
    public = settings.get('allowedPublicUrls')
    if public is not None and (not isinstance(public, list) or not all(isinstance(u, str) and u for u in public)):
        report.error('"allowedPublicUrls" must be an array of URLs.')


def strip_comments(html):
    return re.sub(r'<!--.*?-->', '', html, flags=re.S)


def initialize_arguments(code):
    arguments = []
    for match in re.finditer(r'(?<![\w$.])alleo\s*\??\.\s*initialize\s*\(', code):
        depth = 1
        index = match.end()
        while index < len(code) and depth:
            if code[index] == '(':
                depth += 1
            elif code[index] == ')':
                depth -= 1
            index += 1
        arguments.append(code[match.end():index])
    return arguments


def check_usage(settings, html, report):
    code = strip_comments(html)
    used = set(re.findall(r'(?<![\w$.])alleo\s*\??\.\s*([A-Za-z_$][\w$]*)', code))
    status_values_in_init = any(re.search(r'\bstatusValues\s*[:,}]', args) for args in initialize_arguments(code))
    for name in sorted(used - KNOWN_API):
        report.warn(f'"alleo.{name}" is not a known SDK endpoint.')

    apis = settings.get('requiredAPIfunctions')
    if isinstance(apis, list):
        listed = {a for a in apis if isinstance(a, str)}
        for name in sorted(used - listed):
            report.error(f'"alleo.{name}" is used in the HTML but missing from requiredAPIfunctions.')
        for name in sorted(listed - used):
            report.error(f'"{name}" is in requiredAPIfunctions but not used in the HTML.')

    for name in sorted(used):
        flag = FLAG_FOR_API.get(name)
        if flag and settings.get(flag) is not True:
            report.error(f'"alleo.{name}" is used, so "{flag}" must be true.')
    if status_values_in_init and settings.get('enableActionFlowState') is not True:
        report.error('alleo.initialize({ statusValues }) defines status values, so "enableActionFlowState" must be true.')
    if used and settings.get('enableIframeCommunication') is not True:
        report.error('The HTML uses alleo.*, so "enableIframeCommunication" must be true.')
    flag_users = (used | {'defineStatusValues'}) if status_values_in_init else used
    for flag in sorted(set(FLAG_FOR_API.values())):
        if settings.get(flag) is True and not any(FLAG_FOR_API.get(n) == flag for n in flag_users):
            report.warn(f'"{flag}" is true but no matching alleo.* call was found.')

    has_script = re.search(r'<script\b', code, re.I) is not None
    if has_script and settings.get('iframeAllowScripts') is not True:
        report.error('The HTML contains <script>, so "iframeAllowScripts" must be true.')
    if used and not re.search(r'<EWidgetSDK\s*/?>', html, re.I) and 'getEmbedWidgetMessenger' not in code:
        report.error('alleo.* is used but the SDK is not loaded (add <EWidgetSDK /> in <head>).')
    if re.search(r'\balleo\s*\.\s*triggerAction\s*\(\s*[\'"`]onloaded[\'"`]', code):
        report.error('Do not trigger "onloaded" manually; alleo.initialize() fires it.')
    if used and 'initialize' not in used:
        report.error('The HTML uses alleo.* but never calls alleo.initialize().')

    outgoing = settings.get('outgoingActions')
    if isinstance(outgoing, list):
        declared = {a.get('id') for a in outgoing if isinstance(a, dict) and isinstance(a.get('id'), str)}
        triggered = set(re.findall(r'\balleo\s*\.\s*triggerAction\s*\(\s*[\'"`]([^\'"`]+)[\'"`]', code))
        dynamic = re.search(r'\balleo\s*\.\s*triggerAction\s*\(\s*[^\s\'"`)]', code) is not None
        for action_id in sorted(triggered - declared):
            report.error(f'alleo.triggerAction("{action_id}") has no matching outgoingActions entry.')
        for action_id in sorted(declared - triggered - {'onloaded', None}) if not dynamic else []:
            report.warn(f'Outgoing action "{action_id}" is declared but no literal alleo.triggerAction("{action_id}") was found.')
    incoming = settings.get('incomingActions')
    if isinstance(incoming, list) and incoming and 'onIncomingAction' not in used:
        report.error('incomingActions are declared but alleo.onIncomingAction is never used.')

    public_fetch = re.search(
        r'(?<![\w$.])alleo\s*\??\.\s*fetchProtectedUrl(?:JSON|Text|Binary)\s*\(\s*null\s*,',
        code,
    )
    if public_fetch and not settings.get('allowedPublicUrls'):
        report.error('fetchProtectedUrl* with keyId null needs a non-empty "allowedPublicUrls".')

    for label, pattern in BLOCKED_APIS.items():
        if re.search(pattern, code):
            report.warn(f'Uses {label}, which is blocked inside the sandboxed iframe.')
    if re.search(r'<a\b[^>]*\bhref\s*=\s*["\']?(?!#)', code, re.I) or re.search(r'\b(window\.)?location(\.href)?\s*=', code):
        report.warn('Links or navigation found; content must not navigate outside the iframe.')


def check_scripts_syntax(html, report):
    node = shutil.which('node')
    if not node:
        return
    scripts = re.findall(r'<script\b(?![^>]*\bsrc=)([^>]*)>(.*?)</script>', strip_comments(html), re.S | re.I)
    for index, (attrs, body) in enumerate(scripts):
        type_match = re.search(r'''(?:^|\s)type\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))''', attrs, re.I)
        script_type = ''
        if type_match:
            script_type = next(value for value in type_match.groups() if value is not None).strip().lower()
        if not body.strip() or script_type not in ('', 'text/javascript', 'application/javascript', 'module'):
            continue
        suffix = '.mjs' if script_type == 'module' else '.js'
        with tempfile.NamedTemporaryFile('w', suffix=suffix, delete=False, encoding='utf-8') as handle:
            handle.write(body)
            temp = handle.name
        try:
            result = subprocess.run([node, '--check', temp], capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                detail = next((line for line in result.stderr.splitlines() if 'Error' in line), result.stderr.strip())
                report.error(f'Inline <script> #{index + 1} has a syntax error: {detail}')
        except (OSError, subprocess.SubprocessError) as exc:
            report.warn(f'Could not syntax-check inline <script> #{index + 1}: {exc}')
        finally:
            Path(temp).unlink(missing_ok=True)


def check_previous(settings, previous_path, report):
    previous, _ = parse_footer(read_text(previous_path), Report())
    if not previous:
        report.warn(f'Could not read the footer of {previous_path}; skipped the update checks.')
        return
    if previous.get('contentId') != settings.get('contentId'):
        report.error('"contentId" changed; keep it identical when updating an existing board app.')
    try:
        if float(settings.get('version', '0')) <= float(previous.get('version', '0')):
            report.error('"version" must be higher than the previous version.')
    except (TypeError, ValueError):
        pass


def validate(path, previous=None):
    report = Report()
    accepted_suffixes = ('.AlleoBoardApp.txt', '.AlleoBoardApp', '.Alleo-eWidget.txt')
    if not str(path).endswith(accepted_suffixes):
        report.warn('File name should end with ".AlleoBoardApp.txt"; ".AlleoBoardApp" and legacy ".Alleo-eWidget.txt" are also accepted.')
    text = read_text(path)
    if not text.isascii():
        report.warn('File contains non-ASCII characters; check they are intended.')
    settings, html = parse_footer(text, report)
    check_meta_blocks(html, report)
    if settings is not None:
        check_keys(settings, report)
        check_actions(settings, report)
        check_backends(settings, report)
        check_usage(settings, html, report)
        if previous:
            check_previous(settings, previous, report)
    check_scripts_syntax(html, report)
    return report


def main():
    parser = argparse.ArgumentParser(description='Validate an Alleo board app import file.')
    parser.add_argument('file', help='the <name>.AlleoBoardApp.txt file to check')
    parser.add_argument('--previous', help='the previous version of the same board app (checks contentId and version)')
    args = parser.parse_args()

    report = validate(args.file, args.previous)
    for message in report.errors:
        print(f'ERROR: {message}')
    for message in report.warnings:
        print(f'WARNING: {message}')
    print(f'{len(report.errors)} error(s), {len(report.warnings)} warning(s).')
    sys.exit(1 if report.errors else 0)


if __name__ == '__main__':
    main()
