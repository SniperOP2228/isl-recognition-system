import { useState, useEffect, useRef, useCallback } from 'react';
import { WS_BASE_URL } from '../services/api';

export function useWebSocket(onPredictionReceived, autoConnect = true) {
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [lastPrediction, setLastPrediction] = useState(null);

  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const shouldReconnectRef = useRef(autoConnect);

  // Keep the latest callback without recreating the WebSocket connection
  const callbackRef = useRef(onPredictionReceived);

  useEffect(() => {
    callbackRef.current = onPredictionReceived;
  }, [onPredictionReceived]);

  // Establish WebSocket connection
  const connect = useCallback(() => {
    const currentSocket = wsRef.current;

    if (
      currentSocket &&
      (
        currentSocket.readyState === WebSocket.OPEN ||
        currentSocket.readyState === WebSocket.CONNECTING ||
        currentSocket.readyState === WebSocket.CLOSING
      )
    ) {
      return;
    }

    shouldReconnectRef.current = true;

    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    setConnectionStatus('connecting');

    try {
      const socket = new WebSocket(WS_BASE_URL);
      wsRef.current = socket;

      // Connection established
      socket.onopen = () => {
        if (wsRef.current !== socket) return;

        setConnectionStatus('connected');
        console.log('[WebSocket] Connected to ISL recognition server.');
      };

      // Receive messages from backend
      socket.onmessage = (event) => {
        if (wsRef.current !== socket) return;

        try {
          const data = JSON.parse(event.data);

          // Ignore heartbeat and connection messages
          if (['connected', 'ping', 'pong'].includes(data.type)) {
            return;
          }

          setLastPrediction(data);

          if (callbackRef.current) {
            callbackRef.current(data);
          }

        } catch (err) {
          console.error('[WebSocket] Failed to parse message:', err);
        }
      };

      // Handle connection errors
      socket.onerror = (err) => {
        if (wsRef.current !== socket) return;

        console.error('[WebSocket] Error occurred:', err);
        setConnectionStatus('error');
      };

      // Handle disconnection and automatic reconnection
      socket.onclose = (event) => {
        if (wsRef.current !== socket) return;

        wsRef.current = null;
        setConnectionStatus('disconnected');

        console.log(
          `[WebSocket] Disconnected. Code: ${event.code}, Reason: ${event.reason || 'No reason provided'}`
        );

        if (shouldReconnectRef.current) {
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log('[WebSocket] Attempting automatic reconnection...');
            connect();
          }, 3000);
        }
      };

    } catch (err) {
      console.error('[WebSocket] Exception during connection:', err);
      setConnectionStatus('error');
    }

  }, []);

  // Manually disconnect WebSocket
  const disconnect = useCallback(() => {
    shouldReconnectRef.current = false;

    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    const socket = wsRef.current;
    wsRef.current = null;

    if (socket) {
      socket.close(1000, 'User disconnected');
    }

    setConnectionStatus('disconnected');
    console.log('[WebSocket] Manually disconnected.');

  }, []);

  // Send gesture sequence to backend
  const sendSequence = useCallback((sequence) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      try {
        wsRef.current.send(JSON.stringify({
          sequence,
          timestamp: Date.now()
        }));
        return true;
      } catch (err) {
        console.error('[WebSocket] Failed to send sequence:', err);
        return false;
      }
    }
    return false;
  }, []);

  // Send single webcam frame image (Base64 JPEG) to backend MediaPipe
  const sendImage = useCallback((image) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      try {
        wsRef.current.send(JSON.stringify({
          image,
          timestamp: Date.now()
        }));
        return true;
      } catch (err) {
        console.error('[WebSocket] Failed to send frame image:', err);
        return false;
      }
    }
    return false;
  }, []);

  // Automatically connect and clean up on component unmount
  useEffect(() => {
    if (autoConnect) {
      shouldReconnectRef.current = true;
      connect();
    }

    return () => {
      shouldReconnectRef.current = false;

      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }

      const socket = wsRef.current;
      wsRef.current = null;

      if (socket) {
        socket.close(1000, 'Component cleanup');
      }
    };

  }, [autoConnect, connect]);

  return {
    connectionStatus,
    lastPrediction,
    connect,
    disconnect,
    sendSequence,
    sendImage
  };
}
