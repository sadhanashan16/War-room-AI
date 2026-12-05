import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiRequest, getToken, setToken } from "./apiClient";

const mockFetch = (status, body) =>
  vi.fn().mockResolvedValue({ ok: status < 400, status, json: () => Promise.resolve(body) });

describe("apiClient", () => {
  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
  });
  afterEach(() => vi.unstubAllGlobals());

  it("stores tokens in localStorage when remembered and sessionStorage otherwise", () => {
    setToken("abc", true);
    expect(localStorage.getItem("warroom_jwt_token")).toBe("abc");
    setToken("def", false);
    expect(localStorage.getItem("warroom_jwt_token")).toBeNull();
    expect(getToken()).toBe("def");
    setToken("");
    expect(getToken()).toBe("");
  });

  it("unwraps the {success, data} envelope and sends the bearer token", async () => {
    setToken("tok");
    const fetchMock = mockFetch(200, { success: true, data: { ok: 1 } });
    vi.stubGlobal("fetch", fetchMock);
    await expect(apiRequest("/api/v1/thing")).resolves.toEqual({ ok: 1 });
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe("Bearer tok");
  });

  it("serialises JSON bodies with a content type", async () => {
    const fetchMock = mockFetch(200, { data: {} });
    vi.stubGlobal("fetch", fetchMock);
    await apiRequest("/x", { method: "POST", body: { a: 1 } });
    const init = fetchMock.mock.calls[0][1];
    expect(init.headers["Content-Type"]).toBe("application/json");
    expect(init.body).toBe('{"a":1}');
  });

  it("returns null for 204 responses", async () => {
    vi.stubGlobal("fetch", mockFetch(204, null));
    await expect(apiRequest("/x", { method: "DELETE" })).resolves.toBeNull();
  });

  it("surfaces the first validation error message", async () => {
    vi.stubGlobal(
      "fetch",
      mockFetch(422, { error: { details: { errors: [{ loc: ["body", "password"], msg: "too short" }] } } }),
    );
    await expect(apiRequest("/api/v1/auth/register", { method: "POST", body: {} })).rejects.toThrow("password: too short");
  });

  it("clears the stored token on 401 for non-auth routes only", async () => {
    setToken("tok");
    vi.stubGlobal("fetch", mockFetch(401, { error: { message: "Invalid or expired token" } }));
    await expect(apiRequest("/api/v1/auth/login", { method: "POST", body: {} })).rejects.toThrow();
    expect(getToken()).toBe("tok");
    await expect(apiRequest("/api/v1/players/me")).rejects.toThrow("Invalid or expired token");
    expect(getToken()).toBe("");
  });
});
