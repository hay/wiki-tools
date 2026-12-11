<script setup>
import { WIKIDATA_URL } from '../model.js';

const emit = defineEmits(['sort']);

defineProps({
    properties : {
        type : Array,
        required : true
    },

    sortDirection : {
        type : Number,
        required : true
    },

    sortKey : {
        type : String,
        required : true
    }
});

const HEADERS = {
    id : 'ID',
    label : 'Label',
    description : 'Description',
    types : 'Use',
    datatype : 'Type',
    aliases : 'Aliases'
};
</script>

<template>
    <div class="el-prop-table">
        <p>Click on the column headers to sort by that column.</p>

        <table class="table">
            <thead>
                <tr>
                    <th
                        v-for="(label, key) in HEADERS"
                        v-bind:key="key"
                        v-bind:is-current="key === sortKey ? '' : null"
                        is-sortable
                        v-on:click="emit('sort', key)">
                        {{label}}
                        <span v-if="key === sortKey">{{sortDirection === 1 ? '⬆️' : '⬇️'}}</span>
                    </th>
                    <th>Example</th>
                </tr>
            </thead>
            <tbody>
                <tr
                    v-for="prop in properties"
                    v-bind:key="prop.id">
                    <td>
                        <a
                            v-bind:href="prop.url"
                            target="_blank">{{prop.id}}</a>
                    </td>
                    <td>{{prop.label}}</td>
                    <td>{{prop.description}}</td>
                    <td>{{prop.types}}</td>
                    <td>{{prop.datatype}}</td>
                    <td>
                        <ul
                            v-if="prop.aliases.length"
                            class="list">
                            <li
                                v-for="alias in prop.aliases"
                                v-bind:key="alias">{{alias}}</li>
                        </ul>
                    </td>
                    <td>
                        <ul
                            v-if="prop.examples.length"
                            class="list">
                            <li
                                v-for="qid in prop.examples"
                                v-bind:key="qid">
                                <a v-bind:href="`${WIKIDATA_URL}Q${qid}`">Q{{qid}}</a>
                            </li>
                        </ul>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<style lang="scss" scoped>
.el-prop-table {
    th {
        &[is-sortable] {
            text-decoration: underline;
            cursor: pointer;

            &:hover {
                color: var(--color-link-hover);
            }
        }

        &[is-current] {
            background: var(--color-current);
        }
    }

    .list {
        padding-left: var(--spacing-large);
    }
}
</style>