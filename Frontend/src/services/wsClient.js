/**
 * Resilient WebSocket client for /ws/war-room with heartbeat and exponential backoff reconnect.
 */
import { API_BASE_URL, getToken } from "./apiClient";

export class WarRoomWSClient {
  constructor({ onEvent, onStatusChange }) {
    this.onEvent = onEvent;
    this.onStatusChange = onStatusChange;
    this.ws = null;
    this.closedByUser = false;
    this.attempt = 0;
    this.pingTimer = null;
    this.reconnectTimer = null;
  }

  connect() {
    const token = getToken();
    if (!token) {
      this.onStatusChange?.("disconnected");
      return;
    }
    this.closedByUser = false;
    const wsBase = API_BASE_URL.replace(/^http/, "ws");
    this.onStatusChange?.("connecting");

    try {
      this.ws = new WebSocket(`${wsBase}/ws/war-room?token=${encodeURIComponent(token)}`);
    } catch {
      this.scheduleReconnect();
      return;
    }

    this.ws.onopen = () => {
      this.attempt = 0;
      this.onStatusChange?.("connected");
      this.pingTimer = setInterval(() => {
        if (this.ws?.readyState === WebSocket.OPEN) {
          this.ws.send(JSON.stringify({ type: "ping" }));
        }
      }, 25000);
    };

    this.ws.onmessage = (evt) => {
      try {
        const msg = JSON.parse(evt.data);
        if (msg?.event && msg.event !== "pong") {
          this.onEvent?.(msg);
        }
      } catch {
        // ignore malformed frames
      }
    };

    this.ws.onerror = () => {
      this.onStatusChange?.("disconnected");
    };

    this.ws.onclose = () => {
      clearInterval(this.pingTimer);
      this.pingTimer = null;
      this.onStatusChange?.("disconnected");
      if (!this.closedByUser) this.scheduleReconnect();
    };
  }

  scheduleReconnect() {
    clearTimeout(this.reconnectTimer);
    const delay = Math.min(1000 * 2 ** this.attempt, 15000);
    this.attempt += 1;
    this.reconnectTimer = setTimeout(() => this.connect(), delay);
  }

  disconnect() {
    this.closedByUser = true;
    clearInterval(this.pingTimer);
    clearTimeout(this.reconnectTimer);
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.onStatusChange?.("disconnected");
  }
}
