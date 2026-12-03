
"use client";

import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";

import {
  getHealth,
  getDatabaseHealth,
} from "@/services/health.service";

type Status = "checking" | "connected" | "offline";

export default function SystemStatus() {
  const [backend, setBackend] =
    useState<Status>("checking");

  const [database, setDatabase] =
    useState<Status>("checking");

useEffect(() => {
  console.log("SystemStatus mounted");

  getHealth()
    .then((data) => {
      console.log("Backend response:", data);
      setBackend(
        data.status === "healthy"
          ? "connected"
          : "offline"
      );
    })
    .catch((error) => {
      console.error("Backend error:", error);
      setBackend("offline");
    });

  getDatabaseHealth()
    .then((data) => {
      console.log("Database response:", data);
      setDatabase(
        data.database === "connected"
          ? "connected"
          : "offline"
      );
    })
    .catch((error) => {
      console.error("Database error:", error);
      setDatabase("offline");
    });
}, []);

  function renderStatus(status: Status) {
    return (
      <Badge
        variant={
          status === "offline"
            ? "destructive"
            : "secondary"
        }
        className={
          status === "connected"
            ? "bg-green-100 text-green-700"
            : ""
        }
      >
        {status}
      </Badge>
    );
  }

  return (
    <div className="flex flex-wrap gap-6 text-sm">
      <div className="flex items-center gap-2">
        Backend: {renderStatus(backend)}
      </div>

      <div className="flex items-center gap-2">
        Database: {renderStatus(database)}
      </div>
    </div>
  );
}
