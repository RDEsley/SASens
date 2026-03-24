import { fireEvent, render, screen } from "@testing-library/react";
import TrendDashboard from "./TrendDashboard";

describe("TrendDashboard", () => {
  test("renders empty message when no points", () => {
    render(
      <TrendDashboard
        points={[]}
        days={7}
        onDaysChange={jest.fn()}
        loading={false}
      />
    );

    expect(
      screen.getByText(/ainda nao ha dados suficientes para montar a tendencia/i)
    ).toBeInTheDocument();
  });

  test("calls onDaysChange when range changes", () => {
    const onDaysChange = jest.fn();
    render(
      <TrendDashboard
        points={[{ date: "2026-03-24", positivo: 2, negativo: 1, neutro: 1, total: 4 }]}
        days={7}
        onDaysChange={onDaysChange}
        loading={false}
      />
    );

    fireEvent.change(screen.getByDisplayValue(/ultimos 7 dias/i), {
      target: { value: "14" },
    });

    expect(onDaysChange).toHaveBeenCalledWith(14);
  });
});
