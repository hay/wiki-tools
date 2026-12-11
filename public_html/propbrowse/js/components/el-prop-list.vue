<script setup>
defineProps({
    properties : {
        type : Array,
        required : true
    }
});
</script>

<template>
    <ul class="el-prop-list">
        <li
            v-for="prop in properties"
            v-bind:key="prop.id">
            <a
                v-bind:href="prop.url"
                v-bind:title="prop.description"
                target="_blank">
                <strong>{{prop.id}}</strong> <span>{{prop.label}}</span>
            </a>
        </li>
    </ul>
</template>

<style lang="scss" scoped>
.el-prop-list {
    display: flex;
    flex-wrap: wrap;
    padding: 0;

    li {
        list-style: none;
        width: calc(100% / 3);
        padding: var(--spacing-small) var(--spacing-medium);
    }

    strong {
        display: inline-block;
        width: 5rem;
    }
}
</style>