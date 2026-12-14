import { useState } from "react";

export default function SmartBlurControl() {
  const [isProcessing, setProcessing] = useState(false);
  const handleBlur = async () => {
    setProcessing(true);
    await fetch("http://localhost:5000/detect-blur", { method: "POST" });
    setProcessing(false);
  };

  return (
    <div className="p-4 bg-gray-900 text-white">
      <h2 className="text-xl font-bold">🔍 Smart Background Blur</h2>
      <button
        className="mt-4 bg-purple-600 p-2 rounded"
        onClick={handleBlur}
        disabled={isProcessing}
      >
        {isProcessing ? "Processing..." : "Blur Background"}
      </button>
    </div>
  );
}
