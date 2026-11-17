import { useState, useEffect, useRef, useCallback } from 'react';
import { WS_BASE_URL } from '../services/api';

export function useWebSocket(onPredictionReceived, autoConnect = true) {
  const [connectionStatus, setConnectionStatus] = useState('disconnected'); // 'connecting' | 'connected' | 'disconnected' | 'error'
  const [lastPrediction, setLastPrediction] = useState(null);
  
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const shouldReconnectRef = useRef(autoConnect);

  const connect = useCallback(() => {
    if (wsRef.current && (wsRef.current.readyState === WebSocket.OPEN || wsRef.current.readyState === WebSocket.CONNECTING)) {
      return;
    }

    setConnectionStatus('connecting');
    try {
      const socket = new WebSocket(WS_BASE_URL);

      socket.onopen = () => {
        setConnectionStatus('connected');
        console.log('[WebSocket] Connected to ISL recognition server.');
      };

      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          setLastPrediction(data);
          if (onPredictionReceived) {
            onPredictionReceived(data);
          }
        } catch (err) {
          console.error('[WebSocket] Failed to parse message:', err);
        }
      };

      socket.onclose = (event) => {
        setConnectionStatus('disconnected');
        console.log(`[WebSocket] Disconnected (code: ${event.code}).`);
        if (shouldReconnectRef.current) {
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log('[WebSocket] Attempting auto-reconnect...');
            connect();
          }, 3000);
        }
      };

      socket.onerror = (err) => {
        console.error('[WebSocket] Error occurred:', err);
        setConnectionStatus('error');
      };

      wsRef.current = socket;
    } catch (err) {
      console.error('[WebSocket] Exception during connect:', err);
      setConnectionStatus('error');
    }
  }, [onPredictionReceived]);

  const disconnect = useCallback(() => {
    shouldReconnectRef.current = false;
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setConnectionStatus('disconnected');
  }, []);

  const sendSequence = useCallback((sequence) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        sequence,
        timestamp: Date.now()
      }));
      return true;
    }
    return false;
  }, []);

  useEffect(() => {
    if (autoConnect) {
      shouldReconnectRef.current = true;
      connect();
    }
    return () => {
      shouldReconnectRef.current = false;
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [autoConnect, connect]);

  return {
    connectionStatus,
    lastPrediction,
    connect,
    disconnect,
    sendSequence,
  };
}
