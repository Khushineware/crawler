"use client";

import { use, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { CheckCircle2, Loader2, Globe, FileText, Sparkles, AlertCircle } from "lucide-react";
import { CrawlStatus } from "@/lib/types";
import { Button } from "@/components/ui/button";

export default function IndexingPage({ params }: { params: Promise<{ websiteId: string }> }) {
  const { websiteId } = use(params);
  const router = useRouter();
  const [status, setStatus] = useState<CrawlStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await fetch(`/api/crawl/status/${websiteId}`);
        const data = await response.json();

        if (!response.ok) {
          setError(data.error || "Failed to fetch status");
          return;
        }

        setStatus(data);

        if (data.status === "completed") {
          setTimeout(() => {
            router.push(`/chat/${websiteId}`);
          }, 2000);
        } else if (data.status === "failed") {
          setError(data.message || "Crawl failed");
        }
      } catch (err) {
        setError("Failed to fetch crawl status");
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);

    return () => clearInterval(interval);
  }, [websiteId, router]);

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-red-50 via-white to-orange-50 dark:from-slate-950 dark:via-slate-900 dark:to-red-950 flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white dark:bg-slate-800 p-8 rounded-2xl shadow-xl border border-red-200 dark:border-red-800">
          <div className="text-center space-y-4">
            <AlertCircle className="w-16 h-16 text-red-500 mx-auto" />
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Indexing Failed</h2>
            <p className="text-slate-600 dark:text-slate-400">{error}</p>
            <Button
              onClick={() => router.push("/")}
              className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
            >
              Try Again
            </Button>
          </div>
        </div>
      </div>
    );
  }

  const steps = [
    {
      id: "crawling",
      label: "Crawling Website",
      description: "Discovering and fetching pages",
      icon: Globe,
      active: status?.status === "crawling",
      completed: status?.status === "processing" || status?.status === "completed",
    },
    {
      id: "processing",
      label: "Processing Content",
      description: "Extracting and chunking text",
      icon: FileText,
      active: status?.status === "processing",
      completed: status?.status === "completed",
    },
    {
      id: "embedding",
      label: "Creating Embeddings",
      description: "Generating AI vectors",
      icon: Sparkles,
      active: status?.status === "processing",
      completed: status?.status === "completed",
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 dark:from-slate-950 dark:via-slate-900 dark:to-indigo-950 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="max-w-2xl w-full bg-white/80 dark:bg-slate-800/80 backdrop-blur-sm p-8 rounded-2xl shadow-xl border border-slate-200 dark:border-slate-700"
      >
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">
            {status?.status === "completed" ? "Indexing Complete!" : "Indexing Your Website"}
          </h2>
          <p className="text-slate-600 dark:text-slate-400">
            {status?.message || "Preparing your AI chatbot..."}
          </p>
        </div>

        {status && (
          <div className="mb-8 bg-indigo-50 dark:bg-indigo-950/50 p-4 rounded-xl">
            <div className="flex justify-between text-sm mb-2">
              <span className="text-slate-700 dark:text-slate-300 font-medium">Progress</span>
              <span className="text-indigo-600 dark:text-indigo-400 font-semibold">
                {status.pages_crawled} / {status.total_pages} pages
              </span>
            </div>
            <div className="h-2 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{
                  width: `${Math.min((status.pages_crawled / status.total_pages) * 100, 100)}%`,
                }}
                transition={{ duration: 0.5 }}
                className="h-full bg-gradient-to-r from-indigo-600 to-purple-600"
              />
            </div>
            {status.current_page && (
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-2 truncate">
                Current: {status.current_page}
              </p>
            )}
          </div>
        )}

        <div className="space-y-4">
          {steps.map((step, index) => (
            <motion.div
              key={step.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1 }}
              className={`flex items-center gap-4 p-4 rounded-xl transition-all ${
                step.active
                  ? "bg-indigo-100 dark:bg-indigo-950/50 border-2 border-indigo-400 dark:border-indigo-600"
                  : step.completed
                  ? "bg-green-50 dark:bg-green-950/30 border-2 border-green-400 dark:border-green-700"
                  : "bg-slate-50 dark:bg-slate-800/50 border-2 border-slate-200 dark:border-slate-700"
              }`}
            >
              <div
                className={`flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center ${
                  step.completed
                    ? "bg-green-500"
                    : step.active
                    ? "bg-indigo-600"
                    : "bg-slate-300 dark:bg-slate-600"
                }`}
              >
                {step.completed ? (
                  <CheckCircle2 className="w-6 h-6 text-white" />
                ) : step.active ? (
                  <Loader2 className="w-6 h-6 text-white animate-spin" />
                ) : (
                  <step.icon className="w-6 h-6 text-white" />
                )}
              </div>
              <div className="flex-1">
                <h3
                  className={`font-semibold ${
                    step.active || step.completed
                      ? "text-slate-900 dark:text-white"
                      : "text-slate-500 dark:text-slate-400"
                  }`}
                >
                  {step.label}
                </h3>
                <p className="text-sm text-slate-600 dark:text-slate-400">{step.description}</p>
              </div>
            </motion.div>
          ))}
        </div>

        {status?.status === "completed" && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-6 text-center text-sm text-slate-600 dark:text-slate-400"
          >
            Redirecting to chat...
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
