'use client';

import { useEffect } from 'react';
import { envConfig, validateEnv } from '@/lib/env';

export default function EnvValidator() {
  useEffect(() => {
    const { valid, errors } = validateEnv();
    if (!valid) {
      console.warn('Environment warnings:', errors);
    }
    console.log(`ChalkAI v${envConfig.version} loaded`);
  }, []);

  return null;
}
