<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     Named template: py-event
     Generates a single event dataclass file.
     ============================================================ -->
<xsl:template name="py-event">
  <xsl:param name="evt" as="map(*)"/>
  <xsl:param name="module_name" as="xs:string"/>
  <xsl:param name="module_version" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:param name="enum_names" as="xs:string*"/>
  <xsl:param name="register_names" as="xs:string*"/>
  <xsl:param name="event_names" as="xs:string*"/>
  <xsl:param name="import_module_names" as="xs:string*"/>
  <xsl:param name="FILE_SEP" as="xs:string"/>

  <xsl:variable name="has_extends" select="map:contains($evt, 'extends') and string($evt?extends) != ''"/>

  <xsl:text>###FILE:events/{$evt?name}.py###&#xA;</xsl:text>
  <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
  <xsl:text># Version: {$module_version}&#xA;</xsl:text>
  <xsl:text>from __future__ import annotations&#xA;&#xA;</xsl:text>
  <xsl:text>from dataclasses import dataclass&#xA;</xsl:text>

  <!-- imports for extends -->
  <xsl:if test="$has_extends and kmd:is_local_event(string($evt?extends), $event_names)">
    <xsl:text>&#xA;from .{$evt?extends} import {$evt?extends}&#xA;</xsl:text>
  </xsl:if>
  <xsl:if test="$has_extends and not(kmd:is_local_event(string($evt?extends), $event_names))">
    <xsl:for-each select="$import_module_names[1]">
      <xsl:text>&#xA;from kurento.{.}.events import {$evt?extends}  # noqa: E402&#xA;</xsl:text>
    </xsl:for-each>
  </xsl:if>

  <!-- imports for property types -->
  <xsl:variable name="evt_props" select="$evt?properties"/>
  <xsl:variable name="evt_prop_types_needed" as="xs:string*">
    <xsl:for-each select="1 to array:size($evt_props)">
      <xsl:variable name="p" select="array:get($evt_props, .)"/>
      <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
      <xsl:if test="not(kmd:is_primitive($base)) and not(contains(string($p?type), '&lt;&gt;'))">
        <xsl:value-of select="$base"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>
  <xsl:variable name="evt_unique_types" as="xs:string*" select="distinct-values($evt_prop_types_needed)"/>
  <xsl:for-each select="$evt_unique_types">
    <xsl:variable name="t" select="."/>
    <xsl:choose>
      <xsl:when test="$t = $enum_names or $t = $register_names">
        <xsl:text>from ..complexTypes.{$t} import {$t}&#xA;</xsl:text>
      </xsl:when>
      <xsl:when test="$t = $remote_names">
        <!-- remoteClass refs in event props are str (object_id) -->
      </xsl:when>
      <xsl:otherwise>
        <xsl:for-each select="$import_module_names[1]">
          <xsl:text>from kurento.{.} import {$t}  # noqa: E402&#xA;</xsl:text>
        </xsl:for-each>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:for-each>

  <xsl:text>&#xA;&#xA;</xsl:text>

  <xsl:choose>
    <xsl:when test="$has_extends">
      <xsl:text>@dataclass&#xA;</xsl:text>
      <xsl:text>class {$evt?name}({$evt?extends}):&#xA;</xsl:text>
    </xsl:when>
    <xsl:otherwise>
      <xsl:text>@dataclass&#xA;</xsl:text>
      <xsl:text>class {$evt?name}:&#xA;</xsl:text>
    </xsl:otherwise>
  </xsl:choose>
  <xsl:variable name="doc" select="if (map:contains($evt, 'doc')) then string($evt?doc) else ''"/>
  <xsl:if test="$doc != ''">
    <xsl:value-of select="kmd:docstring($doc, '    ')"/>
  </xsl:if>
  <xsl:choose>
    <xsl:when test="array:size($evt_props) = 0 and $doc = ''">
      <xsl:text>    pass&#xA;</xsl:text>
    </xsl:when>
    <xsl:when test="array:size($evt_props) = 0">
      <xsl:text>    pass&#xA;</xsl:text>
    </xsl:when>
    <xsl:otherwise>
      <xsl:for-each select="1 to array:size($evt_props)">
        <xsl:variable name="p" select="array:get($evt_props, .)"/>
        <xsl:variable name="ptype" select="kmd:reg_prop_type(string($p?type), $remote_names)"/>
        <xsl:text>    {$p?name}: {$ptype}&#xA;</xsl:text>
      </xsl:for-each>
    </xsl:otherwise>
  </xsl:choose>
  <xsl:text>&#xA;</xsl:text>
  <xsl:value-of select="$FILE_SEP"/>
</xsl:template>

</xsl:stylesheet>
