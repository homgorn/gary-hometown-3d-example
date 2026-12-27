/**
 * RunPod Serverless REST API client (`/run` + webhook callback).
 */

export interface RunPodSubmitOptions {
  apiKey: string;
  endpointId: string;
  input: Record<string, unknown>;
  webhookUrl: string;
}

export interface RunPodSubmitResult {
  id: string;
  status: string;
}

export function buildRunPodPayload(input: Record<string, unknown>, webhookUrl: string) {
  return {
    input,
    webhook: webhookUrl,
  };
}

export async function submitRunPodJob(opts: RunPodSubmitOptions): Promise<RunPodSubmitResult> {
  const endpoint = `https://api.runpod.ai/v2/${encodeURIComponent(opts.endpointId)}/run`;
  const res = await fetch(endpoint, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${opts.apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(buildRunPodPayload(opts.input, opts.webhookUrl)),
  });
  if (!res.ok) {
    const errText = await res.text().catch(() => "");
    throw new Error(`RunPod submit failed (${res.status}): ${errText.slice(0, 200)}`);
  }
  const data = (await res.json()) as { id?: string; status?: string };
  if (!data.id) {
    throw new Error("RunPod response missing job id");
  }
  return { id: data.id, status: data.status || "IN_QUEUE" };
}
