<template>
  <router-view />
</template>

<style>
/* 清除浏览器默认的边距，确保背景铺满全屏 */
body, html {
  margin: 0;
  padding: 0;
  height: 100%;
}

#app {
  height: 100%;
}
</style>