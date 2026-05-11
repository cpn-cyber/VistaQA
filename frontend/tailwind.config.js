/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // 设计系统色彩配置
        'background-main': 'rgb(246, 248, 251)',
        'background-secondary': 'rgb(235, 243, 246)',
        'background-card': 'rgb(255, 255, 255)',
        'button-disabled': 'rgb(157, 194, 189)',
        'button-active': 'rgb(15, 118, 110)',
        'function-selected': 'rgb(207, 250, 254)',
        'text-primary': 'rgb(20, 33, 45)',
        'text-secondary': 'rgb(93, 111, 126)',
      },
      boxShadow: {
        'input-card': '0 -4px 24px -2px rgba(15, 118, 110, 0.12), 0 -2px 10px -2px rgba(20, 33, 45, 0.06)',
        'floating': '0 12px 36px -12px rgba(15, 118, 110, 0.18), 0 2px 10px -2px rgba(20, 33, 45, 0.08)',
      },
      animation: {
        'fade-in': 'fadeIn 0.3s ease-out',
        'slide-in': 'slideIn 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        'pulse-subtle': 'pulseSubtle 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideIn: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        pulseSubtle: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.8' },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
}
