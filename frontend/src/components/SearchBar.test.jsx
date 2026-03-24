import { fireEvent, render, screen } from "@testing-library/react";
import SearchBar from "./SearchBar";

describe("SearchBar", () => {
  test("submits valid text", async () => {
    const onAnalyze = jest.fn().mockResolvedValue(undefined);

    render(<SearchBar onAnalyze={onAnalyze} loading={false} />);

    const input = screen.getByPlaceholderText(
      /cole uma mensagem, comentario ou postagem/i
    );
    fireEvent.change(input, { target: { value: "Texto de teste positivo" } });
    fireEvent.click(screen.getByRole("button", { name: /analisar sentimento/i }));

    expect(onAnalyze).toHaveBeenCalledWith("Texto de teste positivo");
  });

  test("shows error for empty text", () => {
    const onAnalyze = jest.fn();

    render(<SearchBar onAnalyze={onAnalyze} loading={false} />);
    fireEvent.click(screen.getByRole("button", { name: /analisar sentimento/i }));

    expect(screen.getByText(/digite um texto para analisar/i)).toBeInTheDocument();
    expect(onAnalyze).not.toHaveBeenCalled();
  });
});
