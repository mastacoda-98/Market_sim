// "use client";

// import { useEffect, useRef, useState } from "react";

// import api from "@/lib/api";

// export default function TestPage() {
//   const [avg, setAvg] = useState(0);

//   const countRef = useRef(0);

//   const totalRef = useRef(0);

//   useEffect(() => {
//     const interval = setInterval(async () => {
//       const start = performance.now();

//       await api.get("/api/stocks");

//       const end = performance.now();

//       const latency = end - start;

//       countRef.current += 1;

//       totalRef.current += latency;

//       const average = totalRef.current / countRef.current;

//       setAvg(average);

//       console.log(
//         "Current:",
//         latency.toFixed(2),
//         "ms | Avg:",
//         average.toFixed(2),
//         "ms",
//       );
//     }, 1000);

//     return () => clearInterval(interval);
//   }, []);

//   return (
//     <div className="p-10">
//       <h1 className="text-2xl font-semibold">Polling Latency Test</h1>

//       <p className="mt-4 text-lg">Average latency: {avg.toFixed(2)} ms</p>
//     </div>
//   );
// }
"use client";

import { useEffect, useRef, useState } from "react";
import api from "@/lib/api";
export default function TestWSPage() {
  const [avg, setAvg] = useState(0);

  const countRef = useRef(0);

  const totalRef = useRef(0);

  useEffect(() => {
    const ws = new WebSocket("wss://localhost:8080/ws/BITM");

    ws.onopen = () => {
      console.log("WebSocket connected");
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      const sent = new Date(data.timestamp).getTime();

      const received = Date.now();

      const latency = received - sent;

      countRef.current += 1;

      totalRef.current += latency;

      const average = totalRef.current / countRef.current;

      setAvg(average);

      console.log(
        "Current WS:",
        latency,
        "ms | Avg:",
        average.toFixed(2),
        "ms",
      );
    };

    ws.onerror = (err) => {
      console.error("WebSocket error:", err);
    };

    ws.onclose = () => {
      console.log("WebSocket closed");
    };

    return () => {
      ws.close();
    };
  }, []);

  return (
    <div className="p-10">
      <h1 className="text-2xl font-semibold">WebSocket Latency Test</h1>

      <p className="mt-4 text-lg">Average latency: {avg.toFixed(2)} ms</p>
    </div>
  );
}
