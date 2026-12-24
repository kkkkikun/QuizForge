import { render, screen } from '@testing-library/react';
import ContentBlocks from './ContentBlocks';

describe('ContentBlocks 富内容块渲染', () => {
  it('按顺序渲染文本、表格与图片', () => {
    render(
      <ContentBlocks
        imageAlt="题目配图"
        blocks={[
          { kind: 'text', text: '题干说明' },
          { kind: 'table', rows: [['步骤', '操作'], ['1', 'POP']] },
          { kind: 'image', src: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg' },
        ]}
      />,
    );
    expect(screen.getByText('题干说明')).toBeInTheDocument();
    expect(screen.getByText('步骤')).toBeInTheDocument();
    expect(screen.getByText('POP')).toBeInTheDocument();
    expect(screen.getByAltText('题目配图')).toHaveAttribute('src', 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg');
  });
});
