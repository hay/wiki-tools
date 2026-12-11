export const WIKIDATA_URL = 'https://www.wikidata.org/wiki/';

// Everything the views need is computed once here, so filtering and sorting
// only do cheap lookups. Objects are frozen, which also keeps Vue from making
// them reactive.
function transformProperty(prop) {
    const aliases = prop.aliases || [];
    const description = prop.description || '';
    const idNumber = parseInt(prop.id.slice(1), 10);
    const label = prop.label || '';
    const types = prop.types ? prop.types.join(', ') : '';

    return Object.freeze({
        aliases : aliases,
        datatype : prop.datatype,
        description : description,
        examples : prop.example || [],
        id : prop.id,
        index : [prop.id, label, description, aliases.join(' ')].join(' ').toLowerCase(),
        label : label,
        sortValues : Object.freeze({
            aliases : aliases.join(' ').toLowerCase(),
            datatype : prop.datatype,
            description : description.toLowerCase(),
            id : idNumber,
            label : label.toLowerCase(),
            types : types.toLowerCase()
        }),
        types : types,
        url : `${WIKIDATA_URL}Property:${prop.id}`
    });
}

export function getDatatypes(properties) {
    const datatypes = new Set(properties.map((prop) => prop.datatype));
    return [...datatypes].sort();
}

export async function loadProperties(url = './props.json') {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(`Could not load ${url}: HTTP ${response.status}`);
    }

    const data = await response.json();
    return Object.freeze(data.map(transformProperty));
}