<template>
  <div class="app-container">
    <nav class="nav-bar">
      <!-- 添加 active-class 配置激活态样式 -->
      <router-link to="/" active-class="active-link">首页</router-link> |
      <router-link to="/camera" active-class="active-link">摄像头</router-link>
    </nav>
  
    <!-- 页面内容容器 -->
    <div class="content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
// 空即可，无需额外代码
</script>

<!-- 1. 全局样式用 <style>（无scoped）；2. 组件样式用 <style scoped> -->
<style>
/* 全局样式（无scoped）：作用于整个页面的body、全局标签 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  padding: 20px;
  font-family: Arial, sans-serif;
}
</style>

<style scoped>
/* 组件内样式（scoped）：作用于当前组件的元素 */
.nav-bar {
  margin-bottom: 20px;  /* 导航和内容区拉开间距 */
}

/* router-link 基础样式 */
.nav-bar a {
  text-decoration: none;  /* 去掉默认下划线 */
  color: #333;            /* 默认文字颜色 */
  padding: 8px 16px;      /* 增加点击区域 */
}

/* router-link 激活态样式（和 template 里的 active-class 对应） */
.nav-bar .active-link {
  color: #409eff;         /* 激活态文字变蓝色 */
  font-weight: bold;      /* 激活态加粗 */
  border-bottom: 2px solid #409eff; /* 激活态下划线 */
}

/* 内容区样式 */
.content {
  padding: 10px;
}
</style>