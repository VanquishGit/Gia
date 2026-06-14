"use client";

import { cn } from "@/lib/utils";
import { useCopyFeedback } from "@/lib/clipboard";
import { Check, Copy } from "lucide-react";

interface ClickableASINProps {
  asin: string;
  className?: string;
}

/**
 * Clickable ASIN component that copies to clipboard on click.
 * Shows copy icon on hover and check icon when copied.
 */
export function ClickableASIN({ asin, className }: ClickableASINProps) {
  const { copied, copy } = useCopyFeedback();

  if (!asin) return <span className={className}>—</span>;

  return (
    <span
      role="button"
      tabIndex={0}
      onClick={(e) => {
        e.stopPropagation();
        copy(asin);
      }}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.stopPropagation();
          e.preventDefault();
          copy(asin);
        }
      }}
      className={cn(
        "relative group cursor-pointer px-1.5 py-0.5 rounded transition-colors inline-flex items-center",
        "hover:bg-primary/10 hover:text-primary",
        copied && "bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300",
        className
      )}
      title="Click to copy ASIN"
    >
      <span className="font-mono text-xs">{asin}</span>
      {copied ? (
        <Check className="absolute -top-3 -right-3 h-3 w-3 text-green-600" />
      ) : (
        <Copy className="absolute -top-3 -right-3 h-3 w-3 opacity-0 group-hover:opacity-100 transition-opacity text-muted-foreground" />
      )}
    </span>
  );
}
