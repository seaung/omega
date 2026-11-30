import tailwindcssAnimate from 'tailwindcss-animate';
export default {
    darkMode: ['class'],
    content: ['./index.html', './src/**/*.{ts,tsx}'],
    theme: {
        container: {
            center: true,
            padding: '2rem',
            screens: { '2xl': '1600px' },
        },
        extend: {
            fontFamily: {
                sans: ['Noto Sans', 'Inter', 'system-ui', 'sans-serif'],
            },
            colors: {
                primary: {
                    DEFAULT: '#1668DC',
                    dark: '#0E4FA3',
                    light: '#37A0FF',
                },
                ink: {
                    DEFAULT: '#0F172A',
                    muted: '#475569',
                },
                surface: '#F5F7FB',
            },
            boxShadow: {
                glass: '0 10px 40px -12px rgba(15, 23, 42, 0.18)',
                glow: '0 0 0 1px rgba(54, 160, 255, 0.18), 0 12px 30px -12px rgba(22, 104, 220, 0.35)',
            },
            keyframes: {
                'fade-up': {
                    '0%': { opacity: '0', transform: 'translateY(8px)' },
                    '100%': { opacity: '1', transform: 'translateY(0)' },
                },
                'pulse-soft': {
                    '0%, 100%': { opacity: '1' },
                    '50%': { opacity: '0.55' },
                },
            },
            animation: {
                'fade-up': 'fade-up 0.35s ease-out both',
                'pulse-soft': 'pulse-soft 2.4s ease-in-out infinite',
            },
        },
    },
    plugins: [tailwindcssAnimate],
};
