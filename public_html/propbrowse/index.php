<?php
    require '../../lib/class-hay.php';

    $hay = new Hay("propbrowse", [
        "default_scripts" => false,
        "use_vite" => true,
        "vite_entry" => "js/main.js",
        "vite_manifest" => "dist/manifest.json"
    ]);

    $hay->header();
?>
<section id="content">
    <div class="flexrow">
        <h1><?php $hay->title(); ?></h1>
    </div>

    <p class="lead"><?php $hay->description(); ?></p>

    <div id="app">
        <p>Loading…</p>
    </div>

    <a href="props.json" download class="center-block btn btn-link">Download all properties as JSON</a>
</section>
<?php
    $hay->footer();
?>