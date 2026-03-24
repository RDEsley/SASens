import { render, screen } from '@testing-library/react';
import App from './App';

test('renders dashboard screen as default route', () => {
  render(<App />);
  const titleElement = screen.getByRole("heading", { name: /painel de inteligencia de sentimentos/i });
  expect(titleElement).toBeInTheDocument();
});
