<script setup>
import { computed, onMounted, ref, shallowRef, watch } from 'vue';
import { getDatatypes, loadProperties } from './model.js';
import ElDatatypeFilter from './components/el-datatype-filter.vue';
import ElPropList from './components/el-prop-list.vue';
import ElPropTable from './components/el-prop-table.vue';

const DEBOUNCE_MS = 150;
const MINIMUM_QUERY_LENGTH = 3;

const PAGE_SIZES = {
    compact : 500,
    detailed : 250
};

const allDatatypes = ref([]);
const allProperties = shallowRef(null);
const debouncedQuery = ref('');
const error = ref(null);
const limit = ref(PAGE_SIZES.compact);
const query = ref('');
const selectedDatatypes = shallowRef(new Set());
const showAll = ref(false);
const sortDirection = ref(1);
const sortKey = ref('label');
const view = ref('compact');

// Last filter result, so a query that extends the previous one (e.g. 'ide' ->
// 'iden') only has to search the previous matches instead of all properties
let lastFilter = null;
let queryTimer = null;

const hasLength = computed(() => {
    return debouncedQuery.value.length >= MINIMUM_QUERY_LENGTH || showAll.value;
});

const filtered = computed(() => {
    if (!hasLength.value || !allProperties.value) {
        return [];
    }

    const datatypes = selectedDatatypes.value;
    const everyDatatype = datatypes.size === allDatatypes.value.length;
    const q = debouncedQuery.value.toLowerCase();

    const canNarrow = lastFilter &&
                      lastFilter.datatypes === datatypes &&
                      q.includes(lastFilter.query);

    const source = canNarrow ? lastFilter.results : allProperties.value;

    const results = source.filter((prop) => {
        return (everyDatatype || datatypes.has(prop.datatype)) && prop.index.includes(q);
    });

    lastFilter = {
        datatypes : datatypes,
        query : q,
        results : results
    };

    return results;
});

const sorted = computed(() => {
    const results = filtered.value;
    const direction = sortDirection.value;
    const key = sortKey.value;

    // props.json is already sorted by label
    if (key === 'label' && direction === 1) {
        return results;
    }

    return [...results].sort((a, b) => {
        const valueA = a.sortValues[key];
        const valueB = b.sortValues[key];

        if (valueA === valueB) {
            return a.sortValues.id - b.sortValues.id;
        }

        return (valueA > valueB ? 1 : -1) * direction;
    });
});

const visible = computed(() => sorted.value.slice(0, limit.value));

function resetDatatypes() {
    selectedDatatypes.value = new Set(allDatatypes.value);
}

function resetFilter() {
    clearTimeout(queryTimer);
    query.value = '';
    debouncedQuery.value = '';
    resetDatatypes();
}

function setSort(key) {
    sortDirection.value = key === sortKey.value ? sortDirection.value * -1 : 1;
    sortKey.value = key;
}

function showMore() {
    limit.value += PAGE_SIZES[view.value];
}

watch(query, (value) => {
    clearTimeout(queryTimer);

    queryTimer = setTimeout(() => {
        debouncedQuery.value = value;
    }, DEBOUNCE_MS);
});

watch(debouncedQuery, (value) => {
    const isShort = value.length < MINIMUM_QUERY_LENGTH;
    view.value = isShort ? 'compact' : 'detailed';

    if (isShort) {
        resetDatatypes();
    }
});

watch([filtered, view], () => {
    limit.value = PAGE_SIZES[view.value];
});

onMounted(async () => {
    try {
        const properties = await loadProperties();
        allDatatypes.value = getDatatypes(properties);
        resetDatatypes();
        allProperties.value = properties;
    } catch (err) {
        error.value = err.message;
    }
});
</script>

<template>
    <div class="vw-app">
        <div
            v-if="error"
            class="alert alert-danger">
            Could not load the properties: {{error}}
        </div>

        <p v-else-if="!allProperties">Loading properties…</p>

        <template v-else>
            <div class="row">
                <div class="col-md-6 col-md-offset-3">
                    <div class="input-group">
                        <span class="input-group-addon">
                            <span class="glyphicon glyphicon-filter"></span>
                        </span>
                        <input
                            v-model.trim="query"
                            v-bind:placeholder="`Type at least ${MINIMUM_QUERY_LENGTH} characters to start filtering`"
                            class="form-control"
                            type="search" />
                    </div>
                </div>

                <div
                    v-show="hasLength"
                    class="col-md-3">
                    <div class="btn-group pull-right">
                        <button
                            v-bind:class="{ active : view === 'detailed' }"
                            v-on:click="view = 'detailed'"
                            class="btn btn-default"
                            type="button">
                            <span class="glyphicon glyphicon-th-large"></span>
                            Detailed
                        </button>
                        <button
                            v-bind:class="{ active : view === 'compact' }"
                            v-on:click="view = 'compact'"
                            class="btn btn-default"
                            type="button">
                            <span class="glyphicon glyphicon-th"></span>
                            Compact
                        </button>
                    </div>
                </div>
            </div>

            <div
                v-if="!hasLength"
                class="alert alert-info intro">
                Filter through {{allProperties.length.toLocaleString()}} properties by typing
                something in the box above. Or <span
                    class="text-link"
                    v-on:click="showAll = true">show all properties</span>.
            </div>

            <template v-else>
                <div class="summary">
                    <span class="count">Found {{sorted.length.toLocaleString()}} results</span>

                    <button
                        class="btn btn-text"
                        type="button"
                        v-on:click="resetFilter()">
                        Reset filter
                    </button>

                    <el-datatype-filter
                        v-model:selected="selectedDatatypes"
                        v-bind:datatypes="allDatatypes" />
                </div>

                <el-prop-list
                    v-if="view === 'compact'"
                    v-bind:properties="visible" />

                <el-prop-table
                    v-else
                    v-bind:properties="visible"
                    v-bind:sort-direction="sortDirection"
                    v-bind:sort-key="sortKey"
                    v-on:sort="setSort" />

                <div
                    v-if="sorted.length > limit"
                    class="more">
                    <p>Showing {{limit.toLocaleString()}} of {{sorted.length.toLocaleString()}} results.</p>

                    <button
                        class="btn btn-default"
                        type="button"
                        v-on:click="showMore()">
                        Show more
                    </button>
                </div>
            </template>
        </template>
    </div>
</template>

<style lang="scss" scoped>
.vw-app {
    .intro {
        margin-top: var(--spacing-large);
    }

    .summary {
        margin: var(--spacing-large) 0 var(--spacing-medium);
        text-align: center;
    }

    .count {
        padding: 6px 12px;
    }

    .more {
        margin: var(--spacing-medium) 0 var(--spacing-large);
        text-align: center;
    }
}
</style>