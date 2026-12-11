<script setup>
import { ref } from 'vue';

const emit = defineEmits(['update:selected']);

const props = defineProps({
    datatypes : {
        type : Array,
        required : true
    },

    selected : {
        type : Set,
        required : true
    }
});

const isOpen = ref(false);

function selectAll(isSelected) {
    emit('update:selected', new Set(isSelected ? props.datatypes : []));
}

function toggle(datatype) {
    const selected = new Set(props.selected);

    if (selected.has(datatype)) {
        selected.delete(datatype);
    } else {
        selected.add(datatype);
    }

    emit('update:selected', selected);
}
</script>

<template>
    <div class="el-datatype-filter">
        <button
            class="btn btn-link"
            type="button"
            v-on:click="isOpen = !isOpen">
            Filter by datatype
        </button>

        <div v-if="isOpen">
            <button
                class="btn btn-link"
                type="button"
                v-on:click="selectAll(true)">
                Select all
            </button>

            <button
                class="btn btn-link"
                type="button"
                v-on:click="selectAll(false)">
                Deselect all
            </button>

            <ul class="list">
                <li
                    v-for="datatype in datatypes"
                    v-bind:key="datatype"
                    class="checkbox">
                    <label>
                        <input
                            type="checkbox"
                            v-bind:checked="selected.has(datatype)"
                            v-on:change="toggle(datatype)" />
                        {{datatype}}
                    </label>
                </li>
            </ul>
        </div>
    </div>
</template>

<style lang="scss" scoped>
.el-datatype-filter {
    .list {
        text-align: left;
        margin: 0 auto;
        max-width: 30rem;
    }
}
</style>