export const envConfig = {
  apiUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  environment: process.env.NODE_ENV || 'development',
  isDevelopment: process.env.NODE_ENV === 'development',
  isProduction: process.env.NODE_ENV === 'production',
  version: process.env.NEXT_PUBLIC_VERSION || '1.0.0'
};

export function validateEnv() {
  const errors: string[] = [];

  if (!envConfig.apiUrl) {
    errors.push('NEXT_PUBLIC_API_URL is not set');
  }

  if (envConfig.isProduction && envConfig.apiUrl.includes('localhost')) {
    errors.push('API URL should not be localhost in production');
  }

  if (errors.length > 0) {
    console.error('Environment validation failed:', errors);
    if (envConfig.isProduction) {
      throw new Error(`Environment validation failed: ${errors.join(', ')}`);
    }
  }

  return { valid: errors.length === 0, errors };
}
