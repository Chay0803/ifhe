import test from 'node:test';
import assert from 'node:assert/strict';
import { buildRegistrationLinkConfig } from './registrationLinks.js';

test('buildRegistrationLinkConfig uses env overrides when provided', () => {
  const config = buildRegistrationLinkConfig({
    VITE_IBS_BBA_URL: 'https://example.com/bba',
    VITE_ONLINE_MBA_URL: 'https://example.com/online-mba'
  });

  assert.equal(config.ibsBbaUrl, 'https://example.com/bba');
  assert.equal(config.onlineMbaUrl, 'https://example.com/online-mba');
  assert.equal(config.applicantLoginUrl, 'https://ifheindia.org/Adm2026/student/login');
});

test('buildRegistrationLinkConfig falls back to defaults', () => {
  const config = buildRegistrationLinkConfig({});

  assert.equal(config.ibsBbaUrl, 'https://ifheindia.org/Adm2026/student/BBA');
  assert.equal(config.icfaitechUgUrl, 'https://ifheindia.org/Adm2026/student/icfaitech2026');
  assert.equal(config.applicantLoginUrl, 'https://ifheindia.org/Adm2026/student/login');
});
