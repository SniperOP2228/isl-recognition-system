import { useState, useEffect, useCallback, useRef } from 'react';

export function useSpeechSynthesis() {
  const [isSupported, setIsSupported] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [paused, setPaused] = useState(false);
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState(null);
  const [rate, setRate] = useState(1.0);
  const [pitch, setPitch] = useState(1.0);
  
  const lastSpokenTextRef = useRef('');

  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      setIsSupported(true);
      
      const updateVoices = () => {
        const available = window.speechSynthesis.getVoices();
        setVoices(available);
        if (available.length > 0 && !selectedVoice) {
          // Default to an English or Indian-English voice if available
          const enVoice = available.find(v => v.lang.includes('en-IN') || v.lang.includes('en-US')) || available[0];
          setSelectedVoice(enVoice);
        }
      };

      updateVoices();
      window.speechSynthesis.onvoiceschanged = updateVoices;
    } else {
      setIsSupported(false);
    }
  }, []);

  const speak = useCallback((text) => {
    if (!isSupported || !text || text.trim() === '') return;

    window.speechSynthesis.cancel(); // Cancel any ongoing speech
    lastSpokenTextRef.current = text;

    const utterance = new SpeechSynthesisUtterance(text);
    if (selectedVoice) utterance.voice = selectedVoice;
    utterance.rate = rate;
    utterance.pitch = pitch;

    utterance.onstart = () => {
      setSpeaking(true);
      setPaused(false);
    };

    utterance.onend = () => {
      setSpeaking(false);
      setPaused(false);
    };

    utterance.onerror = (e) => {
      console.error('Speech synthesis error:', e);
      setSpeaking(false);
      setPaused(false);
    };

    window.speechSynthesis.speak(utterance);
  }, [isSupported, selectedVoice, rate, pitch]);

  const pause = useCallback(() => {
    if (isSupported && speaking && !paused) {
      window.speechSynthesis.pause();
      setPaused(true);
    }
  }, [isSupported, speaking, paused]);

  const resume = useCallback(() => {
    if (isSupported && paused) {
      window.speechSynthesis.resume();
      setPaused(false);
    }
  }, [isSupported, paused]);

  const stop = useCallback(() => {
    if (isSupported) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      setPaused(false);
    }
  }, [isSupported]);

  const repeat = useCallback(() => {
    if (lastSpokenTextRef.current) {
      speak(lastSpokenTextRef.current);
    }
  }, [speak]);

  return {
    isSupported,
    speaking,
    paused,
    voices,
    selectedVoice,
    setSelectedVoice,
    rate,
    setRate,
    pitch,
    setPitch,
    speak,
    pause,
    resume,
    stop,
    repeat,
    lastSpokenText: lastSpokenTextRef.current,
  };
}
