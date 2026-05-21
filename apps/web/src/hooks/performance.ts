import { useEffect, useRef } from 'react';

export function usePerformanceMonitor(componentName: string) {
  const renderTimeRef = useRef(Date.now());

  useEffect(() => {
    const renderTime = Date.now() - renderTimeRef.current;
    if (renderTime > 100) {
      console.warn(`${componentName} slow render: ${renderTime}ms`);
    }
  }, [componentName]);
}

export function useMemoryCleanup(cleanup: () => void) {
  useEffect(() => {
    return cleanup;
  }, [cleanup]);
}

export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => clearTimeout(handler);
  }, [value, delay]);

  return debouncedValue;
}

import { useState } from 'react';

export function useMemoAsync<T>(
  asyncFn: () => Promise<T>,
  deps: unknown[],
  initial: T
): T {
  const [value, setValue] = useState(initial);

  useEffect(() => {
    asyncFn().then(setValue).catch(console.error);
  }, deps);

  return value;
}
