import { jsonResponse } from "./_auth.js";
import { createReport, isStoreConfigured } from "./_store.js";

function escapeHtml(text) {
  return String(text || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

async function notifyTelegram(env, report) {
  const token = String(env?.TELEGRAM_BOT_TOKEN || "").trim();
  const chatId = String(env?.TELEGRAM_CHAT_ID || "").trim();
  if (!token || !chatId) return;

  const category = escapeHtml(report.category || "bug");
  const message = escapeHtml(String(report.message || "").slice(0, 1000));
  const pageUrl = escapeHtml(report.pageUrl || "-");
  const reportId = escapeHtml(report.id || "-");
  const text = [
    "🐞 <b>[FC Seoul Highlights] 새 버그 리포트</b>",
    `• <b>유형</b>: ${category}`,
    `• <b>내용</b>: ${message}`,
    `• <b>페이지</b>: ${pageUrl}`,
    `• <b>ID</b>: <code>${reportId}</code>`,
    `👉 <a href="https://fcseoul-highlights.pages.dev/admin/">Admin에서 확인하기</a>`,
  ].join("\n");

  try {
    await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chat_id: chatId,
        text,
        parse_mode: "HTML",
        disable_web_page_preview: true,
      }),
    });
  } catch {
    // Non-blocking notification: ignore Telegram network errors
  }
}

export async function onRequestPost({ request, env, waitUntil }) {
  if (!isStoreConfigured(env)) {
    return jsonResponse(
      {
        error: "KV_NOT_BOUND",
        message: "버그 리포트 저장소(BUG_REPORTS KV)가 아직 연결되지 않았습니다.",
      },
      503
    );
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ error: "INVALID_JSON", message: "요청 형식이 올바르지 않습니다." }, 400);
  }

  const enriched = {
    ...body,
    userAgent: body?.userAgent || request.headers.get("User-Agent") || "",
    pageUrl: body?.pageUrl || request.headers.get("Referer") || "",
  };

  const result = await createReport(env, enriched);
  if (result.error) {
    return jsonResponse({ error: "VALIDATION_ERROR", message: result.error }, result.status || 400);
  }

  const tgPromise = notifyTelegram(env, result.report);
  if (typeof waitUntil === "function") {
    waitUntil(tgPromise);
  } else {
    await tgPromise;
  }

  return jsonResponse(
    {
      ok: true,
      id: result.report.id,
      createdAt: result.report.createdAt,
    },
    201
  );
}
