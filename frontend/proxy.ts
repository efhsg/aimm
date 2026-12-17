import { NextResponse, type NextRequest } from "next/server";

export const config = { matcher: "/api/v1/:path*" };

// Vóór de rewrite naar de API, ook voor mutaties en toegang.
export function proxy(request: NextRequest) {
  const versie = request.headers.get("X-AIMM-Build");
  if (versie && versie !== process.env.NEXT_PUBLIC_AIMM_BUILD) {
    return new NextResponse(null, {
      status: 409,
      headers: { "X-AIMM-Build": process.env.NEXT_PUBLIC_AIMM_BUILD!, "Cache-Control": "no-store" },
    });
  }
  return NextResponse.next();
}
