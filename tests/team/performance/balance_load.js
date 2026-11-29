import http from 'k6/http';
import { check } from 'k6';
import { Rate } from 'k6/metrics';

const baseUrl = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const unexpectedFailures = new Rate('unexpected_failures');

export const options = {
  scenarios: {
    balance_load: {
      executor: 'constant-vus',
      vus: Number(__ENV.VUS || 1),
      duration: __ENV.DURATION || '70s',
      gracefulStop: '0s',
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<=500'],
    unexpected_failures: ['rate<0.01'],
  },
};

export function setup() {
  const loginPage = http.get(`${baseUrl}/accounts/login/`);
  const csrfCookie = loginPage.cookies.csrftoken?.[0]?.value;

  if (!csrfCookie) {
    throw new Error('Login page did not set the CSRF cookie.');
  }

  const loginResponse = http.post(
    `${baseUrl}/accounts/login/`,
    {
      username: 'emp1',
      password: 'Test@12345',
      csrfmiddlewaretoken: csrfCookie,
    },
    {
      headers: {
        Referer: `${baseUrl}/accounts/login/`,
        Cookie: `csrftoken=${csrfCookie}`,
      },
      redirects: 0,
    },
  );

  const sessionCookie = loginResponse.cookies.sessionid?.[0]?.value;
  const loginSucceeded = check(loginResponse, {
    'login returns redirect': (response) => response.status === 302,
    'login creates session cookie': () => Boolean(sessionCookie),
  });

  if (!loginSucceeded || !sessionCookie) {
    throw new Error(`Synthetic employee login failed with status ${loginResponse.status}.`);
  }

  return { sessionCookie };
}

export default function (data) {
  const response = http.get(`${baseUrl}/balance/`, {
    headers: { Cookie: `sessionid=${data.sessionCookie}` },
    redirects: 0,
  });

  const expectedResponse = check(response, {
    'balance returns HTTP 200': (result) => result.status === 200,
    'balance page content is present': (result) => result.body.includes('Leave Balance'),
  });

  unexpectedFailures.add(!expectedResponse);
}
