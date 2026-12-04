
import {
  Stethoscope,
  Users,
  CalendarDays,
  ClipboardList,
} from "lucide-react";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

const stats = [
  { title: "Total doctors", icon: Stethoscope },
  { title: "Total patients", icon: Users },
  { title: "Total appointments", icon: CalendarDays },
  { title: "Specializations", icon: ClipboardList },
];

export default function AdminPage() {
  return (
    <div className="space-y-6">

      <div>
        <h2 className="text-3xl font-bold text-slate-900">
          Admin Dashboard
        </h2>

        <p className="mt-1 text-slate-500">
          Manage your clinic from one place.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map(({ title, icon: Icon }) => (
          <Card key={title}>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-sm font-medium">
                {title}
              </CardTitle>

              <Icon className="h-5 w-5 text-teal-600" />
            </CardHeader>

            <CardContent>
              <p className="text-3xl font-bold">—</p>
              <p className="mt-1 text-xs text-slate-500">
                Data coming soon
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent appointments</CardTitle>
        </CardHeader>

        <CardContent className="py-12 text-center text-sm text-slate-500">
          Appointment data coming soon.
        </CardContent>
      </Card>

    </div>
  );
}
