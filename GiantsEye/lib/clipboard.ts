/**
 * Theese are reusable clipboard utilities for copying text.
 */

import { useState } from "react";

/**
 * Copy text to clipboard.
 * @param text - The text to copy
 * @returns Promise<boolean> - true if successful
 */
export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (err) {
    console.error("Failed to copy:", err);
    return false;
  }
}

/**
 * React hook for copy-to-clipboard with visual feedback.
 * @param duration - How long to show "copied" state (ms)
 * @returns { copied, copy } - copied state and copy function
 */
export function useCopyFeedback(duration = 2000) {
  const [copied, setCopied] = useState(false);
  
  const copy = async (text: string) => {
    const success = await copyToClipboard(text);
    if (success) {
      setCopied(true);
      setTimeout(() => setCopied(false), duration);
    }
    return success;
  };
  
  return { copied, copy };
}
