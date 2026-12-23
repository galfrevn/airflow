import { NextResponse, type NextRequest } from "next/server";
import { LANG_HEADER, langOfPath } from "@/lib/requestlang";

export function proxy(request: NextRequest): NextResponse {
  const headers = new Headers(request.headers);
  headers.set(LANG_HEADER, langOfPath(request.nextUrl.pathname));
  return NextResponse.next({ request: { headers } });
}

export const config = { matcher: "/((?!_next/|download|.*\\..*).*)" };
