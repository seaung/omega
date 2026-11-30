declare const _default: {
    darkMode: ["class"];
    content: string[];
    theme: {
        container: {
            center: true;
            padding: string;
            screens: {
                '2xl': string;
            };
        };
        extend: {
            fontFamily: {
                sans: [string, string, string, string];
            };
            colors: {
                primary: {
                    DEFAULT: string;
                    dark: string;
                    light: string;
                };
                ink: {
                    DEFAULT: string;
                    muted: string;
                };
                surface: string;
            };
            boxShadow: {
                glass: string;
                glow: string;
            };
            keyframes: {
                'fade-up': {
                    '0%': {
                        opacity: string;
                        transform: string;
                    };
                    '100%': {
                        opacity: string;
                        transform: string;
                    };
                };
                'pulse-soft': {
                    '0%, 100%': {
                        opacity: string;
                    };
                    '50%': {
                        opacity: string;
                    };
                };
            };
            animation: {
                'fade-up': string;
                'pulse-soft': string;
            };
        };
    };
    plugins: {
        handler: () => void;
    }[];
};
export default _default;
