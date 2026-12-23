import { shareAlt } from "@/lib/share/text";
import { renderShare, SHARE_SIZE, SHARE_TYPE } from "@/lib/share/render";

export const alt = shareAlt("home", "es");
export const size = SHARE_SIZE;
export const contentType = SHARE_TYPE;

export default function Image(): Promise<Response> {
  return renderShare("home", "es");
}
