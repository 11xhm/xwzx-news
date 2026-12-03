import { defineStore } from 'pinia';

/**
 * 主题：只负责「品牌色」和「深浅模式」两件事
 * - 品牌色写进 --brand-color，style.css 里已把它映射到 --van-primary-color
 * - 深浅模式写进 <html data-theme="dark">，由 style.css 的令牌覆盖
 */
export const useThemeStore = defineStore('theme', {
  state: () => ({
    currentTheme: localStorage.getItem('theme') || 'light',
    themes: {
      light: {
        name: '浅色模式',
        backgroundColor: '#f4f5f7',
        textColor: '#1a1a1a',
        primaryColor: '#e93b3d',
        secondaryColor: '#f2f3f5',
        isDark: false,
      },
      dark: {
        name: '深色模式',
        backgroundColor: '#121212',
        textColor: '#e8e8e8',
        primaryColor: '#ff5c5e',
        secondaryColor: '#2c2c2c',
        isDark: true,
      },
      blue: {
        name: '蓝色主题',
        backgroundColor: '#eef6ff',
        textColor: '#1a1a1a',
        primaryColor: '#1989fa',
        secondaryColor: '#dbeafe',
        isDark: false,
      },
      green: {
        name: '绿色主题',
        backgroundColor: '#f0fbf5',
        textColor: '#1a1a1a',
        primaryColor: '#21b06b',
        secondaryColor: '#d8f5e6',
        isDark: false,
      },
    },
  }),

  getters: {
    getCurrentTheme: (state) => state.currentTheme,
    getThemeConfig: (state) => state.themes[state.currentTheme] || state.themes.light,
    getAllThemes: (state) =>
      Object.keys(state.themes).map((key) => ({
        id: key,
        name: state.themes[key].name,
        primaryColor: state.themes[key].primaryColor,
      })),
  },

  actions: {
    setTheme(themeName) {
      if (this.themes[themeName]) {
        this.currentTheme = themeName;
        localStorage.setItem('theme', themeName);
        this.applyTheme();
      }
    },

    applyTheme() {
      const theme = this.themes[this.currentTheme] || this.themes.light;
      const root = document.documentElement;

      // 品牌色 + 浅色底（供自定义样式使用）
      root.style.setProperty('--brand-color', theme.primaryColor);
      root.style.setProperty('--bg-page', theme.backgroundColor);
      root.style.setProperty('--text-primary', theme.textColor);
      root.style.setProperty('--bg-skeleton', theme.secondaryColor);

      // 深浅模式标记：style.css 里 html[data-theme='dark'] 会覆盖整套令牌
      root.dataset.theme = theme.isDark ? 'dark' : 'light';
    },

    initTheme() {
      this.applyTheme();
    },
  },
});
