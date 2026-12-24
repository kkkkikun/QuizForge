import { useState } from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ScrollPractice from './ScrollPractice';
import type { AnswerMap, Question } from '../types';

const QUESTIONS: Question[] = [
  {
    id: 1, type: 'choice', question: '1+1=?', options: ['A. 1', 'B. 2'], answer: 'B',
    explanation: '基础加法', tags: ['数学'], important: true,
  },
  {
    id: 2, type: 'choice', question: '2+2=?', options: ['A. 3', 'B. 4'], answer: 'B', tags: ['数学'],
  },
  {
    id: 3, type: 'blank', question: '3+3=[6]', answer: ['6'], tags: ['数学'],
  },
];

function Harness({ onExit }: { onExit?: () => void }) {
  const [answers, setAnswers] = useState<AnswerMap>({});
  return (
    <ScrollPractice
      questionsList={QUESTIONS}
      userAnswers={answers}
      quizId="test"
      quizTitle="测试题库"
      onAnswer={(id, v) => setAnswers(prev => ({ ...prev, [id]: v }))}
      onExit={onExit ?? (() => {})}
    />
  );
}

describe('ScrollPractice 整卷滚动模式', () => {
  it('一次性渲染全部题目，并支持在原位作答与查看反馈', async () => {
    render(<Harness />);
    expect(screen.getByText('1+1=?')).toBeInTheDocument();
    expect(screen.getByText('2+2=?')).toBeInTheDocument();
    expect(screen.getByText('第 3 题')).toBeInTheDocument();
    expect(screen.getByText('已答 0 / 3')).toBeInTheDocument();
    expect(screen.getByText('重点考题')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /B\. 2/ }));
    expect(await screen.findByText('答对了!')).toBeInTheDocument();
    expect(screen.getByText('基础加法')).toBeInTheDocument();
    expect(screen.getByText('已答 1 / 3')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /A\. 3/ }));
    expect(await screen.findByText('答错了!')).toBeInTheDocument();
    expect(screen.getByText('已答 2 / 3')).toBeInTheDocument();
  });

  it('点击返回主页触发退出', async () => {
    const onExit = vi.fn();
    render(<Harness onExit={onExit} />);
    await userEvent.click(screen.getByRole('button', { name: /返回主页/ }));
    expect(onExit).toHaveBeenCalledTimes(1);
  });
});
