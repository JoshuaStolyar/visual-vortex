import { NextResponse } from "next/server";
import { Resend } from "resend";

export async function POST(req: Request) {
  const resend = new Resend(process.env.RESEND_API_KEY);
  const body = await req.json();

  // New site: step-by-step survey sends { path: "creator" | "brand", answers: {...} }
  if (body && typeof body === "object" && body.answers && typeof body.answers === "object") {
    return sendSurvey(resend, String(body.path === "brand" ? "brand" : "creator"), body.answers as Record<string, unknown>);
  }

  const { name, email, channel, message } = body;

  if (!name || !email || !channel) {
    return NextResponse.json({ error: "Missing required fields" }, { status: 400 });
  }

  try {
    const { error } = await resend.emails.send({
      from: "Visual Vortex Applications <onboarding@resend.dev>",
      to: "visualvortexcreators@gmail.com",
      replyTo: email,
      subject: `New Application: ${name} — ${channel}`,
      html: `
        <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto; padding: 24px; background: #0a0014; color: #ffffff; border-radius: 12px;">
          <h2 style="color: #a855f7; margin-bottom: 24px;">New Application Received</h2>

          <table style="width: 100%; border-collapse: collapse;">
            <tr>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10; color: #ffffff60; width: 40%;">Name</td>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10;">${name}</td>
            </tr>
            <tr>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10; color: #ffffff60;">Email</td>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10;"><a href="mailto:${email}" style="color: #a855f7;">${email}</a></td>
            </tr>
            <tr>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10; color: #ffffff60;">Social Link</td>
              <td style="padding: 10px 0; border-bottom: 1px solid #ffffff10;">${channel}</td>
            </tr>
            <tr>
              <td style="padding: 10px 0; color: #ffffff60; vertical-align: top;">Message</td>
              <td style="padding: 10px 0;">${message || "—"}</td>
            </tr>
          </table>

          <div style="margin-top: 24px; padding: 16px; background: #ffffff08; border-radius: 8px; border-left: 3px solid #a855f7;">
            <p style="margin: 0; color: #ffffff60; font-size: 13px;">Reply directly to this email to respond to ${name}.</p>
          </div>
        </div>
      `,
    });

    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send email" }, { status: 500 });
    }

    return NextResponse.json({ success: true });
  } catch (err) {
    console.error("Unexpected error:", err);
    return NextResponse.json({ error: "Failed to send email" }, { status: 500 });
  }
}

const LABELS: Record<string, string> = {
  name: "Name", email: "Email", discord: "Discord", linkedin: "LinkedIn", youtube: "YouTube", tiktok: "TikTok",
  instagram: "Instagram", site: "Website", size: "Size", need: "Goal", need_context: "Context",
  looking: "Looking for", success: "Success looks like", success_context: "Context",
};
const esc = (v: string) => v.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const val = (v: unknown) => (Array.isArray(v) ? v.map(String).join(", ") : String(v ?? "")).trim().slice(0, 4000);

async function sendSurvey(resend: Resend, path: string, answers: Record<string, unknown>) {
  const name = val(answers.name);
  const email = val(answers.email);
  if (!name || !(email || val(answers.discord) || val(answers.linkedin))) {
    return NextResponse.json({ error: "Missing required fields" }, { status: 400 });
  }
  const rows = Object.entries(answers)
    .filter(([k, v]) => k in LABELS && val(v))
    .map(([k, v]) => `<tr><td style="padding:10px 0;border-bottom:1px solid #ffffff14;color:#ffffff80;width:38%;vertical-align:top">${LABELS[k]}</td><td style="padding:10px 0;border-bottom:1px solid #ffffff14">${esc(val(v))}</td></tr>`)
    .join("");
  const kind = path === "brand" ? "Brand" : "Creator";
  try {
    const { error } = await resend.emails.send({
      from: "Visual Vortex Applications <onboarding@resend.dev>",
      to: "visualvortexcreators@gmail.com",
      ...(email.includes("@") ? { replyTo: email } : {}),
      subject: `New ${kind} application: ${name}`,
      html: `<div style="font-family:sans-serif;max-width:600px;margin:0 auto;padding:24px;background:#140805;color:#fff;border-radius:12px">
        <h2 style="color:${path === "brand" ? "#7cc0ff" : "#ff9a4d"};margin:0 0 20px">New ${kind} application</h2>
        <table style="width:100%;border-collapse:collapse">${rows}</table></div>`,
    });
    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send email" }, { status: 500 });
    }
    return NextResponse.json({ success: true });
  } catch (err) {
    console.error("Unexpected error:", err);
    return NextResponse.json({ error: "Failed to send email" }, { status: 500 });
  }
}
