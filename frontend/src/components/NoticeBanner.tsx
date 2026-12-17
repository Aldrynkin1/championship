import { CircleCheck, CircleX, X } from "lucide-react";
import type { Notice } from "../types";

interface Props {
  notice: Notice | null;
  onDismiss: () => void;
}

export function NoticeBanner({ notice, onDismiss }: Props) {
  if (!notice) return null;
  const Icon = notice.error ? CircleX : CircleCheck;
  return (
    <div
      className={`notice ${notice.error ? "notice-error" : ""}`}
      role="status"
    >
      <Icon size={18} />
      <p>{notice.message}</p>
      <button
        className="icon-button"
        onClick={onDismiss}
        aria-label="Закрыть уведомление"
      >
        <X size={16} />
      </button>
    </div>
  );
}
