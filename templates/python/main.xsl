<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<xsl:output method="text" encoding="UTF-8"/>

<!-- Include common functions (kmd:snake, kmd:cap, kmd:uncap, kmd:base_type,
     kmd:is_primitive, kmd:is_remote_class, kmd:pydefault,
     topo-sort-registers, topo-sort-items) -->
<xsl:include href="../common/functions.xsl"/>

<!-- Include Python-specific functions (kmd:pytype, kmd:docstring, kmd:reg_prop_type,
     kmd:is_local_enum, kmd:is_local_register, kmd:is_local_event, kmd:is_local_remote) -->
<xsl:include href="functions.xsl"/>

<!-- Include named templates -->
<xsl:include href="complex_type.xsl"/>
<xsl:include href="event.xsl"/>
<xsl:include href="remote_class.xsl"/>
<xsl:include href="indexes.xsl"/>

<!-- ============================================================
     Main entry point
     ============================================================ -->
<xsl:template match="/">
  <xsl:variable name="kmd" select="parse-json(/*/@kmd)"/>
  <xsl:variable name="module_name" select="$kmd?name"/>
  <xsl:variable name="module_version" select="$kmd?version"/>

  <!-- file separator constant -->
  <xsl:variable name="FILE_SEP" select="'###FILE_BOUNDARY###&#xA;'"/>

  <!-- remoteClass name list -->
  <xsl:variable name="remote_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($kmd?remoteClasses)">
      <xsl:value-of select="array:get($kmd?remoteClasses, .)?name"/>
    </xsl:for-each>
  </xsl:variable>

  <!-- arrays -->
  <xsl:variable name="complex_types" select="$kmd?complexTypes"/>
  <xsl:variable name="events" select="$kmd?events"/>
  <xsl:variable name="remote_classes" select="$kmd?remoteClasses"/>

  <!-- ENUM name list -->
  <xsl:variable name="enum_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($complex_types)">
      <xsl:variable name="ct" select="array:get($complex_types, .)"/>
      <xsl:if test="$ct?typeFormat = 'ENUM'">
        <xsl:value-of select="$ct?name"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>

  <!-- REGISTER name list -->
  <xsl:variable name="register_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($complex_types)">
      <xsl:variable name="ct" select="array:get($complex_types, .)"/>
      <xsl:if test="$ct?typeFormat = 'REGISTER'">
        <xsl:value-of select="$ct?name"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>

  <!-- event name list -->
  <xsl:variable name="event_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($events)">
      <xsl:value-of select="array:get($events, .)?name"/>
    </xsl:for-each>
  </xsl:variable>

  <!-- abstract remoteClass name list -->
  <xsl:variable name="abstract_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($remote_classes)">
      <xsl:variable name="rc" select="array:get($remote_classes, .)"/>
      <xsl:if test="map:contains($rc, 'abstract') and $rc?abstract = true()">
        <xsl:value-of select="$rc?name"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>

  <!-- non-abstract remoteClass name list -->
  <xsl:variable name="concrete_names" as="xs:string*">
    <xsl:for-each select="1 to array:size($remote_classes)">
      <xsl:variable name="rc" select="array:get($remote_classes, .)"/>
      <xsl:if test="not(map:contains($rc, 'abstract') and $rc?abstract = true())">
        <xsl:value-of select="$rc?name"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>

  <!-- import module names -->
  <xsl:variable name="import_module_names" as="xs:string*">
    <xsl:if test="map:contains($kmd, 'imports')">
      <xsl:for-each select="1 to array:size($kmd?imports)">
        <xsl:value-of select="string(array:get($kmd?imports, .)?name)"/>
      </xsl:for-each>
    </xsl:if>
  </xsl:variable>

  <!-- ========== ENUM complexTypes — each in its own file ========== -->
  <xsl:for-each select="1 to array:size($complex_types)">
    <xsl:variable name="ct" select="array:get($complex_types, .)"/>
    <xsl:if test="$ct?typeFormat = 'ENUM'">
      <xsl:call-template name="py-complex-type">
        <xsl:with-param name="ct" select="$ct"/>
        <xsl:with-param name="module_name" select="$module_name"/>
        <xsl:with-param name="module_version" select="$module_version"/>
        <xsl:with-param name="remote_names" select="$remote_names"/>
        <xsl:with-param name="enum_names" select="$enum_names"/>
        <xsl:with-param name="register_names" select="$register_names"/>
        <xsl:with-param name="import_module_names" select="$import_module_names"/>
        <xsl:with-param name="FILE_SEP" select="$FILE_SEP"/>
      </xsl:call-template>
    </xsl:if>
  </xsl:for-each>

  <!-- ========== REGISTER complexTypes (topologically sorted) — each in its own file ========== -->
  <xsl:variable name="registers" as="map(*)*">
    <xsl:for-each select="1 to array:size($complex_types)">
      <xsl:variable name="ct" select="array:get($complex_types, .)"/>
      <xsl:if test="$ct?typeFormat = 'REGISTER'">
        <xsl:sequence select="$ct"/>
      </xsl:if>
    </xsl:for-each>
  </xsl:variable>

  <xsl:variable name="sorted_registers" as="map(*)*">
    <xsl:call-template name="topo-sort-registers">
      <xsl:with-param name="remaining" select="$registers"/>
      <xsl:with-param name="emitted_names" select="()"/>
      <xsl:with-param name="depth" select="0"/>
    </xsl:call-template>
  </xsl:variable>

  <xsl:for-each select="$sorted_registers">
    <xsl:variable name="ct" select="."/>
    <xsl:call-template name="py-complex-type">
      <xsl:with-param name="ct" select="$ct"/>
      <xsl:with-param name="module_name" select="$module_name"/>
      <xsl:with-param name="module_version" select="$module_version"/>
      <xsl:with-param name="remote_names" select="$remote_names"/>
      <xsl:with-param name="enum_names" select="$enum_names"/>
      <xsl:with-param name="register_names" select="$register_names"/>
      <xsl:with-param name="import_module_names" select="$import_module_names"/>
      <xsl:with-param name="FILE_SEP" select="$FILE_SEP"/>
    </xsl:call-template>
  </xsl:for-each>

  <!-- ========== Event classes (topologically sorted) — each in its own file ========== -->
  <xsl:variable name="event_list" as="map(*)*">
    <xsl:for-each select="1 to array:size($events)">
      <xsl:sequence select="array:get($events, .)"/>
    </xsl:for-each>
  </xsl:variable>

  <xsl:variable name="sorted_events" as="map(*)*">
    <xsl:call-template name="topo-sort-items">
      <xsl:with-param name="remaining" select="$event_list"/>
      <xsl:with-param name="emitted_names" select="()"/>
      <xsl:with-param name="depth" select="0"/>
    </xsl:call-template>
  </xsl:variable>

  <xsl:for-each select="$sorted_events">
    <xsl:variable name="evt" select="."/>
    <xsl:call-template name="py-event">
      <xsl:with-param name="evt" select="$evt"/>
      <xsl:with-param name="module_name" select="$module_name"/>
      <xsl:with-param name="module_version" select="$module_version"/>
      <xsl:with-param name="remote_names" select="$remote_names"/>
      <xsl:with-param name="enum_names" select="$enum_names"/>
      <xsl:with-param name="register_names" select="$register_names"/>
      <xsl:with-param name="event_names" select="$event_names"/>
      <xsl:with-param name="import_module_names" select="$import_module_names"/>
      <xsl:with-param name="FILE_SEP" select="$FILE_SEP"/>
    </xsl:call-template>
  </xsl:for-each>

  <!-- ========== _MediaObjectBase ========== -->
  <!-- Only emit for core module (no imports means core) -->
  <xsl:if test="not(map:contains($kmd, 'imports')) or array:size($kmd?imports) = 0">
    <xsl:text>###FILE:_MediaObjectBase.py###&#xA;</xsl:text>
    <xsl:text># AUTO-GENERATED from {$module_name}.kmd.json — do not edit manually&#xA;</xsl:text>
    <xsl:text># Version: {$module_version}&#xA;</xsl:text>
    <xsl:text>from __future__ import annotations&#xA;&#xA;</xsl:text>
    <xsl:text>from typing import TYPE_CHECKING&#xA;&#xA;</xsl:text>
    <xsl:text>if TYPE_CHECKING:&#xA;</xsl:text>
    <xsl:text>    from kurento.client import KurentoClient&#xA;&#xA;&#xA;</xsl:text>
    <xsl:text>class _MediaObjectBase:&#xA;</xsl:text>
    <xsl:text>    """Base class providing RPC client binding."""&#xA;&#xA;</xsl:text>
    <xsl:text>    def __init__(self, client: "KurentoClient", object_id: str) -> None:&#xA;</xsl:text>
    <xsl:text>        self._client = client&#xA;</xsl:text>
    <xsl:text>        self._id = object_id&#xA;</xsl:text>
    <xsl:text>        client._objects.register(object_id, self)&#xA;&#xA;</xsl:text>
    <xsl:text>    async def release(self) -> None:&#xA;</xsl:text>
    <xsl:text>        """Release this media object on the server."""&#xA;</xsl:text>
    <xsl:text>        await self._client.release(self._id)&#xA;</xsl:text>
    <xsl:text>&#xA;</xsl:text>
    <xsl:value-of select="$FILE_SEP"/>
  </xsl:if>

  <!-- ========== remoteClasses (topologically sorted) — each in its own file ========== -->
  <xsl:variable name="rc_list" as="map(*)*">
    <xsl:for-each select="1 to array:size($remote_classes)">
      <xsl:sequence select="array:get($remote_classes, .)"/>
    </xsl:for-each>
  </xsl:variable>

  <xsl:variable name="sorted_rcs" as="map(*)*">
    <xsl:call-template name="topo-sort-items">
      <xsl:with-param name="remaining" select="$rc_list"/>
      <xsl:with-param name="emitted_names" select="()"/>
      <xsl:with-param name="depth" select="0"/>
    </xsl:call-template>
  </xsl:variable>

  <xsl:for-each select="$sorted_rcs">
    <xsl:variable name="rc" select="."/>
    <xsl:call-template name="py-remote-class">
      <xsl:with-param name="rc" select="$rc"/>
      <xsl:with-param name="module_name" select="$module_name"/>
      <xsl:with-param name="module_version" select="$module_version"/>
      <xsl:with-param name="remote_names" select="$remote_names"/>
      <xsl:with-param name="enum_names" select="$enum_names"/>
      <xsl:with-param name="register_names" select="$register_names"/>
      <xsl:with-param name="event_names" select="$event_names"/>
      <xsl:with-param name="abstract_names" select="$abstract_names"/>
      <xsl:with-param name="concrete_names" select="$concrete_names"/>
      <xsl:with-param name="import_module_names" select="$import_module_names"/>
      <xsl:with-param name="FILE_SEP" select="$FILE_SEP"/>
    </xsl:call-template>
  </xsl:for-each>

  <!-- ========== Index files ========== -->
  <xsl:call-template name="py-indexes">
    <xsl:with-param name="kmd" select="$kmd"/>
    <xsl:with-param name="module_name" select="$module_name"/>
    <xsl:with-param name="module_version" select="$module_version"/>
    <xsl:with-param name="enum_names" select="$enum_names"/>
    <xsl:with-param name="sorted_registers" select="$sorted_registers"/>
    <xsl:with-param name="sorted_events" select="$sorted_events"/>
    <xsl:with-param name="sorted_rcs" select="$sorted_rcs"/>
    <xsl:with-param name="abstract_names" select="$abstract_names"/>
    <xsl:with-param name="FILE_SEP" select="$FILE_SEP"/>
  </xsl:call-template>

</xsl:template>

</xsl:stylesheet>
