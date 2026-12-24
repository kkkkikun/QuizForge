import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';
import EssayQuestion from './question/EssayQuestion';
import type { Question } from '../types';

const essayQ: Question = {
  id: 1,
  type: 'essay',
  question: '简述编译过程',
  tags: [],
  answer: '词法分析 → 语法分析',
  answerBlocks: [
    { kind: 'text', text: '参考步骤一' },
    { kind: 'table', rows: [['状态', 'a'], ['0', '1']] },
    { kind: 'image', src: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg' },
  ],
};

describe('EssayQuestion 主观题自评', () => {
  it('点击查看参考答案后渲染文本、表格与配图并回调 viewed', async () => {
    const onAnswer = vi.fn();
    render(<EssayQuestion question={essayQ} isAnswered={false} onAnswer={onAnswer} />);
    expect(screen.queryByText('参考步骤一')).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /查看参考答案/ }));
    expect(onAnswer).toHaveBeenCalledWith('viewed');
    expect(screen.getByText('参考步骤一')).toBeInTheDocument();
    expect(screen.getByText('状态')).toBeInTheDocument();
    expect(screen.getByText('0')).toBeInTheDocument();
    expect(screen.getByAltText('参考答案配图')).toHaveAttribute('src', essayQ.answerBlocks![2].kind === 'image' ? essayQ.answerBlocks![2].src : '');
  });

  it('无 answerBlocks 时回退显示纯文本参考答案', () => {
    const plain: Question = { ...essayQ, answerBlocks: undefined };
    render(<EssayQuestion question={plain} isAnswered onAnswer={() => {}} />);
    expect(screen.getByText('词法分析 → 语法分析')).toBeInTheDocument();
  });
});
