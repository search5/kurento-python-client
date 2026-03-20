<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     Named template: py-indexes
     Generates __init__.py files for complexTypes, events,
     abstracts, and the main module package.
     ============================================================ -->
<xsl:template name="py-indexes">
  <xsl:param name="kmd" as="map(*)"/>
  <xsl:param name="module_name" as="xs:string"/>
  <xsl:param name="module_version" as="xs:string"/>
  <xsl:param name="enum_names" as="xs:string*"/>
  <xsl:param name="sorted_registers" as="map(*)*"/>
  <xsl:param name="sorted_events" as="map(*)*"/>
  <xsl:param name="sorted_rcs" as="map(*)*"/>
  <xsl:param name="abstract_names" as="xs:string*"/>
  <xsl:param name="FILE_SEP" as="xs:string"/>

  <!-- ========== complexTypes/__init__.py ========== -->
  <xsl:text>###FILE:complexTypes/__init__.py###&#xA;</xsl:text>
  <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
  <xsl:text># Version: {$module_version}&#xA;</xsl:text>
  <xsl:for-each select="$enum_names">
    <xsl:text>from .{.} import {.}&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:for-each select="$sorted_registers">
    <xsl:text>from .{.?name} import {.?name}&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:text>&#xA;__all__ = [&#xA;</xsl:text>
  <xsl:for-each select="$enum_names">
    <xsl:text>    &quot;{.}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:for-each select="$sorted_registers">
    <xsl:text>    &quot;{.?name}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:text>]&#xA;</xsl:text>
  <xsl:value-of select="$FILE_SEP"/>

  <!-- ========== events/__init__.py ========== -->
  <xsl:text>###FILE:events/__init__.py###&#xA;</xsl:text>
  <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
  <xsl:text># Version: {$module_version}&#xA;</xsl:text>
  <xsl:for-each select="$sorted_events">
    <xsl:text>from .{.?name} import {.?name}&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:text>&#xA;__all__ = [&#xA;</xsl:text>
  <xsl:for-each select="$sorted_events">
    <xsl:text>    &quot;{.?name}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:text>]&#xA;</xsl:text>
  <xsl:value-of select="$FILE_SEP"/>

  <!-- ========== abstracts/__init__.py ========== -->
  <xsl:if test="count($abstract_names) &gt; 0">
    <xsl:text>###FILE:abstracts/__init__.py###&#xA;</xsl:text>
    <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
    <xsl:text># Version: {$module_version}&#xA;</xsl:text>
    <xsl:for-each select="$sorted_rcs">
      <xsl:variable name="rc" select="."/>
      <xsl:if test="map:contains($rc, 'abstract') and $rc?abstract = true()">
        <xsl:text>from .{$rc?name} import {$rc?name}&#xA;</xsl:text>
      </xsl:if>
    </xsl:for-each>
    <xsl:text>&#xA;__all__ = [&#xA;</xsl:text>
    <xsl:for-each select="$sorted_rcs">
      <xsl:variable name="rc" select="."/>
      <xsl:if test="map:contains($rc, 'abstract') and $rc?abstract = true()">
        <xsl:text>    &quot;{$rc?name}&quot;,&#xA;</xsl:text>
      </xsl:if>
    </xsl:for-each>
    <xsl:text>]&#xA;</xsl:text>
    <xsl:value-of select="$FILE_SEP"/>
  </xsl:if>

  <!-- ========== __init__.py — re-exports everything ========== -->
  <xsl:text>###FILE:__init__.py###&#xA;</xsl:text>
  <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
  <xsl:text># Version: {$module_version}&#xA;</xsl:text>

  <!-- cross-module imports -->
  <xsl:if test="map:contains($kmd, 'imports')">
    <xsl:variable name="imports" select="$kmd?imports"/>
    <xsl:for-each select="1 to array:size($imports)">
      <xsl:variable name="imp" select="array:get($imports, .)"/>
      <xsl:variable name="imp_name" select="string($imp?name)"/>
      <xsl:text>from kurento.{$imp_name} import *  # noqa: F403&#xA;</xsl:text>
    </xsl:for-each>
  </xsl:if>

  <!-- re-export _MediaObjectBase (core only) -->
  <xsl:if test="not(map:contains($kmd, 'imports')) or array:size($kmd?imports) = 0">
    <xsl:text>from ._MediaObjectBase import _MediaObjectBase&#xA;</xsl:text>
  </xsl:if>

  <!-- re-export complexTypes -->
  <xsl:text>from .complexTypes import *  # noqa: F403,F401&#xA;</xsl:text>

  <!-- re-export events -->
  <xsl:text>from .events import *  # noqa: F403,F401&#xA;</xsl:text>

  <!-- re-export abstracts -->
  <xsl:if test="count($abstract_names) &gt; 0">
    <xsl:text>from .abstracts import *  # noqa: F403,F401&#xA;</xsl:text>
  </xsl:if>

  <!-- re-export concrete remoteClasses -->
  <xsl:for-each select="$sorted_rcs">
    <xsl:variable name="rc" select="."/>
    <xsl:if test="not(map:contains($rc, 'abstract') and $rc?abstract = true())">
      <xsl:text>from .{$rc?name} import {$rc?name}&#xA;</xsl:text>
    </xsl:if>
  </xsl:for-each>

  <xsl:text>&#xA;__all__ = [&#xA;</xsl:text>
  <!-- _MediaObjectBase (core only) -->
  <xsl:if test="not(map:contains($kmd, 'imports')) or array:size($kmd?imports) = 0">
    <xsl:text>    &quot;_MediaObjectBase&quot;,&#xA;</xsl:text>
  </xsl:if>
  <!-- all enum names -->
  <xsl:for-each select="$enum_names">
    <xsl:text>    &quot;{.}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <!-- all register names -->
  <xsl:for-each select="$sorted_registers">
    <xsl:text>    &quot;{.?name}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <!-- all event names -->
  <xsl:for-each select="$sorted_events">
    <xsl:text>    &quot;{.?name}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <!-- all remoteClass names -->
  <xsl:for-each select="$sorted_rcs">
    <xsl:text>    &quot;{.?name}&quot;,&#xA;</xsl:text>
  </xsl:for-each>
  <xsl:text>]&#xA;</xsl:text>
  <xsl:value-of select="$FILE_SEP"/>

</xsl:template>

</xsl:stylesheet>
