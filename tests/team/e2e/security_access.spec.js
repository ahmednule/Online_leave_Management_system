// Defensive access-control checks for both leave workflows.
// These tests use only synthetic local data and normal browser actions.
const { test, expect, reset, state, create, login } = require('./helpers');

test.describe('Security access decisions', () => {
  test.beforeEach(() => {
    reset();
  });

  test('SEC-ACCESS-01 anonymous user is redirected from the balance page', async ({ page }) => {
    await page.goto('/balance/');

    await expect(page).toHaveURL(/\/accounts\/login\/\?next=\/balance\/$/);
  });

  test('SEC-ACCESS-02 employee is denied the admin leave list', async ({ page }) => {
    await login(page, 'emp1');
    const response = await page.goto('/leaves/admin/');

    expect(response.status()).toBe(404);
  });

  test('SEC-ACCESS-03 admin is allowed to open the admin leave list', async ({ page }) => {
    await login(page, 'admin1');
    const response = await page.goto('/leaves/admin/');

    expect(response.status()).toBe(200);
    await expect(page.getByText('Admin - Leave Management')).toBeVisible();
  });

  test("SEC-ACCESS-04 employee is denied another employee's application", async ({ page }) => {
    const applicationId = create('emp2', 'Annual Leave', '2027-06-01', '2027-06-03');
    await login(page, 'emp1');
    const response = await page.goto(`/leave/${applicationId}/`);

    expect(response.status()).toBe(404);
  });

  test("SEC-ACCESS-05 admin is allowed to view an employee's application", async ({ page }) => {
    const applicationId = create('emp1', 'Annual Leave', '2027-06-01', '2027-06-03');
    await login(page, 'admin1');
    const response = await page.goto(`/leave/${applicationId}/`);

    expect(response.status()).toBe(200);
    await expect(page.getByText(`Application ID #${applicationId}`)).toBeVisible();
  });

  test('SEC-ACCESS-06 employee cannot approve and persisted state is unchanged', async ({ page }) => {
    const applicationId = create('emp1', 'Annual Leave', '2027-06-01', '2027-06-03');
    await login(page, 'emp1');
    const response = await page.goto(`/leaves/admin/${applicationId}/approve/`);

    expect(response.status()).toBe(404);
    const application = state().applications.find((item) => item.id === applicationId);
    expect(application.status).toBe('Pending');
    expect(state().balances.emp1.annual).toBe(20);
  });
});
