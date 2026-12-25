import { test, expect } from '@playwright/test';

test('软件工程综合大题：11 道主观题、流程图/表格与参考答案配图', async ({ page }) => {
  await page.goto('/QuizForge/');
  await expect(page.getByRole('link', { name: /软件工程综合大题/ })).toBeVisible();
  await page.getByRole('link', { name: /软件工程综合大题/ }).click();

  await expect(page.getByRole('button', { name: /主观 \(11\)/ })).toBeVisible();
  await page.getByRole('button', { name: /主观 \(11\)/ }).click();
  await page.getByRole('button', { name: /整卷滚动模式/ }).click();

  await expect(page.locator('section[id^="question-"]')).toHaveCount(11);

  // 第 1 题：基本路径测试例一（题干代码 → 流图 + 测试用例表）
  const q1 = page.locator('#question-1');
  await expect(q1.getByText(/前置条件：n > 0/)).toBeVisible();
  await expect(q1.locator('img')).toHaveCount(0);
  await q1.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q1.getByText('P4：1-3-5-7-8')).toBeVisible();
  await expect(q1.getByText('n 为奇数且是 3 的倍数（走 1→3→4）')).toBeVisible();
  const img1 = q1.getByAltText('参考答案配图');
  await img1.scrollIntoViewIfNeeded();
  await expect.poll(async () => img1.evaluate((el) => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);

  // 第 2 题：基本路径测试例二（补全入口节点 2，修正 P1 输入）
  const q2 = page.locator('#question-2');
  await q2.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q2.getByText('P2：1-2-3-4-8-2-9')).toBeVisible();
  await expect(q2.getByText('20, 12, 13')).toBeVisible();

  // 第 3 题：ATM 用例图
  const q3 = page.locator('#question-3');
  await q3.getByRole('button', { name: /查看参考答案/ }).click();
  const img3 = q3.getByAltText('参考答案配图');
  await img3.scrollIntoViewIfNeeded();
  await expect.poll(async () => img3.evaluate((el) => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);

  // 第 7 题：活动表在题干中，答案是网络图 + 工期/关键活动
  const q7 = page.locator('#question-7');
  await expect(q7.getByText('依赖 B、C')).toBeVisible();
  await q7.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q7.getByText('关键活动：A、C、D、E、F、G')).toBeVisible();
  const img7 = q7.getByAltText('参考答案配图');
  await img7.scrollIntoViewIfNeeded();
  await expect.poll(async () => img7.evaluate((el) => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);

  // 第 11 题：车票状态转换表 + 状态图
  const q11 = page.locator('#question-11');
  await q11.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q11.getByText('超时未付款')).toBeVisible();
  await expect(q11.getByText('已用状态 S3')).toBeVisible();
  const img11 = q11.getByAltText('参考答案配图');
  await img11.scrollIntoViewIfNeeded();
  await expect.poll(async () => img11.evaluate((el) => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
});
