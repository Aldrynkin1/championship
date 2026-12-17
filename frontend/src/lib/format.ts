const rubles = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 });

export function formatMoney(value: number | null | undefined): string {
  return value == null ? "—" : `${rubles.format(value)} ₽`;
}

export function isTargetEmployer(company: string): boolean {
  const name = company.toLocaleLowerCase("ru-RU");
  return name.includes("конфетки") && name.includes("бараночки");
}

export function errorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : "Не удалось выполнить запрос.";
}
