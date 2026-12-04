
import { HeartPulse, Loader2 } from "lucide-react";

export function LoadingScreen() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50">

      <div className="mb-5 rounded-xl bg-teal-600 p-4 text-white">
        <HeartPulse className="h-8 w-8" />
      </div>

      <div
        role="status"
        className="flex items-center gap-2 text-sm text-slate-500"
      >
        <Loader2 className="h-5 w-5 animate-spin" />
        Loading Smart Clinic...
      </div>

    </div>
  );
}
