import { test, expect } from '@playwright/test';

test('编译原理主观题：筛选、参考答案表格与配图', async ({ page }) => {
  await page.goto('/QuizForge/');
  await expect(page.getByRole('link', { name: /编译原理综合复习/ })).toBeVisible();
  await page.getByRole('link', { name: /编译原理综合复习/ }).click();
  await expect(page.getByRole('button', { name: /主观 \(50\)/ })).toBeVisible();
  await page.getByRole('button', { name: /主观 \(50\)/ }).click();

  await page.locator('button[title*="NFA 的五元组与子集法确定化"]').click();
  await expect(page.getByText('主观题').first()).toBeVisible();
  await expect(page.getByText('重点考题').first()).toBeVisible();
  await page.getByRole('button', { name: /查看参考答案/ }).click();

  await expect(page.getByText('由此得到 DFA 的转移函数（A 为初态，C 为终态）：')).toBeVisible();
  await expect(page.locator('table').first()).toBeVisible();
  await expect(page.getByAltText('参考答案配图')).toBeVisible();
  await expect(page.getByText('已查看参考答案')).toBeVisible();
});

test('编译原理题26：题干表格在作答前可见，答案表格展开后可见', async ({ page }) => {
  await page.goto('/QuizForge/');
  await page.getByRole('link', { name: /编译原理综合复习/ }).click();
  await expect(page.getByRole('button', { name: /主观 \(50\)/ })).toBeVisible();
  await page.getByRole('button', { name: /主观 \(50\)/ }).click();

  await page.locator('button[title*="LL(1)分析法求解"]').click();
  await expect(page.getByText('假设某文法及其 LL(1) 分析表如下')).toBeVisible();
  await expect(page.getByText('POP，PUSH(dBA)').first()).toBeVisible();
  await expect(page.getByText('第10步')).toBeVisible();

  await page.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(page.getByText('分析过程如下（共 10 行，每行 0.5 分）：')).toBeVisible();
  await expect(page.getByText('S 行、a 列')).toBeVisible();
  await expect(page.getByText('已查看参考答案')).toBeVisible();
});

test('编译原理补录重点题：题8/13/17 含表格、配图与重点标记', async ({ page }) => {
  await page.goto('/QuizForge/');
  await page.getByRole('link', { name: /编译原理综合复习/ }).click();
  await page.getByRole('button', { name: /主观 \(50\)/ }).click();
  await page.getByRole('button', { name: /整卷滚动模式/ }).click();

  await expect(page.getByText('重点考题')).toHaveCount(22);

  const q8 = page.locator('#question-210');
  await expect(q8.getByText('其中初态为 0，终态为 {2, 5}。')).toBeVisible();
  await expect(q8.locator('table').first()).toBeVisible();
  await expect(q8.getByText('初始划分：终态组 {2, 5}')).toHaveCount(0);
  await q8.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q8.getByText('初始划分：终态组 {2, 5}')).toBeVisible();
  await expect(q8.locator('table').nth(1)).toBeVisible();
  await expect(q8.getByText('已查看参考答案')).toBeVisible();

  const q13 = page.locator('#question-211');
  await expect(q13.getByText('重点考题')).toBeVisible();
  await q13.getByRole('button', { name: /查看参考答案/ }).click();
  await q13.getByAltText('参考答案配图').scrollIntoViewIfNeeded();
  await expect(q13.getByAltText('参考答案配图')).toBeVisible();

  const q17 = page.locator('#question-212');
  await expect(q17.getByText('重点考题')).toBeVisible();
  await q17.getByRole('button', { name: /查看参考答案/ }).click();
  await expect(q17.getByText('FOLLOW(E) = {#, )}')).toBeVisible();
});
