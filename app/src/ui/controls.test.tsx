import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Button, ModeTabs, Segmented, TextField, Toggle } from './controls';

describe('componentes', () => {
  it('Button só-ícone tem nome acessível', () => {
    render(<Button icon="plus" iconOnly label="Nova camada" />);
    expect(screen.getByRole('button', { name: 'Nova camada' }).className).toContain('am-btn-icon');
  });

  it('ModeTabs sempre tem as quatro etapas, na ordem', () => {
    render(<ModeTabs value="Desenhar" onChange={() => {}} available={['Desenhar']} />);
    const tabs = screen.getAllByRole('tab');
    expect(tabs.map((t) => t.textContent)).toEqual(['Desenhar', 'Esqueleto', 'Rosto', 'Animar']);
    expect(tabs[0].getAttribute('aria-selected')).toBe('true');
    expect((tabs[1] as HTMLButtonElement).disabled).toBe(true);
  });

  it('Segmented é um radiogroup e anda com as setas', () => {
    const onChange = vi.fn();
    render(<Segmented label="fps" value={12} onChange={onChange} options={[{ value: 12, label: '12 fps' }, { value: 24, label: '24 fps' }]} />);
    expect(screen.getByRole('radio', { name: '12 fps' }).getAttribute('aria-checked')).toBe('true');
    fireEvent.keyDown(screen.getByRole('radiogroup'), { key: 'ArrowRight' });
    expect(onChange).toHaveBeenCalledWith(24);
  });

  it('Toggle é um switch', () => {
    const onChange = vi.fn();
    render(<Toggle checked={false} onChange={onChange}>Referência</Toggle>);
    fireEvent.click(screen.getByRole('switch'));
    expect(onChange).toHaveBeenCalledWith(true);
  });

  it('TextField mostra o erro ligado ao campo', () => {
    render(<TextField label="Nome" error="Escreva um nome" defaultValue="" />);
    const input = screen.getByLabelText('Nome');
    expect(input.getAttribute('aria-invalid')).toBe('true');
    expect(document.getElementById(input.getAttribute('aria-describedby')!)?.textContent).toBe('Escreva um nome');
  });
});
