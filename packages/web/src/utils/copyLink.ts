import { toast } from "sonner";
import { frontendUrl } from "./platform";

export const copyLink = async (path: string) => {
  try {
    await navigator.clipboard.writeText(`${frontendUrl.origin}${path}`);
    toast.success("Link copied to clipboard");
  } catch {
    toast.error("Failed to copy link");
  }
};
