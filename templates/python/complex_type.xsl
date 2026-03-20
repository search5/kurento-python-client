<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     Named template: py-complex-type
     Generates a single ENUM or REGISTER complexType file.
     ============================================================ -->
<xsl:template name="py-complex-type">
  <xsl:param name="ct" as="map(*)"/>
  <xsl:param name="module_name" as="xs:string"/>
  <xsl:param name="module_version" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:param name="enum_names" as="xs:string*"/>
  <xsl:param name="register_names" as="xs:string*"/>
  <xsl:param name="import_module_names" as="xs:string*"/>
  <xsl:param name="FILE_SEP" as="xs:string"/>

  <xsl:choose>
    <!-- ===== ENUM ===== -->
    <xsl:when test="$ct?typeFormat = 'ENUM'">
      <xsl:text>###FILE:complexTypes/{$ct?name}.py###&#xA;</xsl:text>
      <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
      <xsl:text># Version: {$module_version}&#xA;</xsl:text>
      <xsl:text>from __future__ import annotations&#xA;&#xA;</xsl:text>
      <xsl:text>from enum import Enum&#xA;&#xA;&#xA;</xsl:text>

      <xsl:text>class {$ct?name}(Enum):&#xA;</xsl:text>
      <xsl:variable name="doc" select="if (map:contains($ct, 'doc')) then string($ct?doc) else ''"/>
      <xsl:if test="$doc != ''">
        <xsl:value-of select="kmd:docstring($doc, '    ')"/>
      </xsl:if>
      <xsl:variable name="vals" select="$ct?values"/>
      <xsl:for-each select="1 to array:size($vals)">
        <xsl:variable name="v" select="array:get($vals, .)"/>
        <xsl:text>    {$v} = &quot;{$v}&quot;&#xA;</xsl:text>
      </xsl:for-each>
      <xsl:text>&#xA;</xsl:text>
      <xsl:value-of select="$FILE_SEP"/>
    </xsl:when>

    <!-- ===== REGISTER ===== -->
    <xsl:when test="$ct?typeFormat = 'REGISTER'">
      <xsl:variable name="has_extends" select="map:contains($ct, 'extends') and string($ct?extends) != ''"/>

      <xsl:text>###FILE:complexTypes/{$ct?name}.py###&#xA;</xsl:text>
      <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
      <xsl:text># Version: {$module_version}&#xA;</xsl:text>
      <xsl:text>from __future__ import annotations&#xA;&#xA;</xsl:text>
      <xsl:text>from dataclasses import dataclass, field&#xA;</xsl:text>
      <xsl:text>from typing import Optional&#xA;</xsl:text>

      <!-- imports for this REGISTER file -->
      <!-- if extends another REGISTER in this module -->
      <xsl:if test="$has_extends and kmd:is_local_register(string($ct?extends), $register_names)">
        <xsl:text>&#xA;from .{$ct?extends} import {$ct?extends}&#xA;</xsl:text>
      </xsl:if>
      <!-- if extends a REGISTER from an imported module -->
      <xsl:if test="$has_extends and not(kmd:is_local_register(string($ct?extends), $register_names))">
        <xsl:for-each select="$import_module_names[1]">
          <xsl:variable name="imp_name" select="."/>
          <!-- We can't know which imported module defines the type, so use a general import -->
        </xsl:for-each>
        <xsl:text>&#xA;</xsl:text>
        <xsl:for-each select="$import_module_names[1]">
          <xsl:text>from kurento.{.} import {$ct?extends}  # noqa: E402&#xA;</xsl:text>
        </xsl:for-each>
      </xsl:if>

      <!-- import local enum/register types used in properties -->
      <xsl:variable name="props" select="$ct?properties"/>
      <xsl:variable name="prop_types_needed" as="xs:string*">
        <xsl:for-each select="1 to array:size($props)">
          <xsl:variable name="p" select="array:get($props, .)"/>
          <xsl:variable name="base" select="kmd:base_type(string($p?type))"/>
          <xsl:if test="not(kmd:is_primitive($base)) and not(kmd:is_remote_class($base, $remote_names)) and not(contains(string($p?type), '&lt;&gt;'))">
            <xsl:if test="not($has_extends and $base = string($ct?extends))">
              <xsl:value-of select="$base"/>
            </xsl:if>
          </xsl:if>
        </xsl:for-each>
      </xsl:variable>
      <!-- deduplicate and emit imports -->
      <xsl:variable name="unique_prop_types" as="xs:string*" select="distinct-values($prop_types_needed)"/>
      <xsl:for-each select="$unique_prop_types">
        <xsl:variable name="t" select="."/>
        <xsl:choose>
          <xsl:when test="$t = $enum_names">
            <xsl:text>from .{$t} import {$t}&#xA;</xsl:text>
          </xsl:when>
          <xsl:when test="$t = $register_names">
            <xsl:text>from .{$t} import {$t}&#xA;</xsl:text>
          </xsl:when>
          <xsl:otherwise>
            <!-- from imported module -->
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
          <xsl:text>class {$ct?name}({$ct?extends}):&#xA;</xsl:text>
        </xsl:when>
        <xsl:otherwise>
          <xsl:text>@dataclass&#xA;</xsl:text>
          <xsl:text>class {$ct?name}:&#xA;</xsl:text>
        </xsl:otherwise>
      </xsl:choose>
      <xsl:variable name="doc" select="if (map:contains($ct, 'doc')) then string($ct?doc) else ''"/>
      <xsl:if test="$doc != ''">
        <xsl:value-of select="kmd:docstring($doc, '    ')"/>
      </xsl:if>
      <xsl:choose>
        <xsl:when test="array:size($props) = 0 and $doc = ''">
          <xsl:text>    pass&#xA;</xsl:text>
        </xsl:when>
        <xsl:when test="array:size($props) = 0">
          <xsl:text>    pass&#xA;</xsl:text>
        </xsl:when>
        <xsl:otherwise>
          <!-- optional fields last -->
          <xsl:for-each select="1 to array:size($props)">
            <xsl:variable name="p" select="array:get($props, .)"/>
            <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
            <xsl:if test="not($is_optional)">
              <xsl:variable name="ptype" select="kmd:reg_prop_type(string($p?type), $remote_names)"/>
              <xsl:text>    {$p?name}: {$ptype}&#xA;</xsl:text>
            </xsl:if>
          </xsl:for-each>
          <xsl:for-each select="1 to array:size($props)">
            <xsl:variable name="p" select="array:get($props, .)"/>
            <xsl:variable name="is_optional" select="map:contains($p, 'optional') and $p?optional = true()"/>
            <xsl:if test="$is_optional">
              <xsl:variable name="ptype" select="kmd:reg_prop_type(string($p?type), $remote_names)"/>
              <xsl:variable name="has_default" select="map:contains($p, 'defaultValue')"/>
              <xsl:choose>
                <xsl:when test="$has_default">
                  <xsl:text>    {$p?name}: Optional[{$ptype}] = {kmd:pydefault($p?defaultValue)}&#xA;</xsl:text>
                </xsl:when>
                <xsl:otherwise>
                  <xsl:text>    {$p?name}: Optional[{$ptype}] = None&#xA;</xsl:text>
                </xsl:otherwise>
              </xsl:choose>
            </xsl:if>
          </xsl:for-each>
        </xsl:otherwise>
      </xsl:choose>
      <xsl:text>&#xA;</xsl:text>
      <xsl:value-of select="$FILE_SEP"/>
    </xsl:when>
  </xsl:choose>
</xsl:template>

</xsl:stylesheet>
